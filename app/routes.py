"""
Rotas da aplicação:

- GET/POST /            -> tela de login
- GET      /logout      -> encerra a sessão
- GET      /agenda      -> tela principal (protegida por login)
- GET      /api/agendamentos -> proxy que busca os dados na API (mockada)
                                 e trata os cenários de falha exigidos.
"""

import logging
import sqlite3

import requests
from flask import (
    Blueprint,
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash

from app.db import get_connection

bp = Blueprint("routes", __name__)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("agenda_medica")

CAMPOS_OBRIGATORIOS = [
    "paciente",
    "cpf",
    "medico",
    "especialidade",
    "data",
    "horario",
    "convenio",
    "status",
]


@bp.route("/", methods=["GET", "POST"])
def login():
    erro = None

    if request.method == "POST":
        identificador = (request.form.get("identificador") or "").strip()
        senha = request.form.get("senha") or ""

        if not identificador or not senha:
            erro = "Informe usuário/e-mail e senha."
            return render_template("login.html", erro=erro)

        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM usuarios WHERE username = ? OR email = ?",
                (identificador, identificador),
            )
            usuario = cursor.fetchone()
            conn.close()
        except sqlite3.Error:
            logger.exception("Erro de conexão com o banco de dados durante login.")
            erro = "Não foi possível acessar o banco de dados no momento. Tente novamente mais tarde."
            return render_template("login.html", erro=erro)

        if usuario is None or not check_password_hash(usuario["senha_hash"], senha):
            erro = "Usuário ou senha inválidos."
            return render_template("login.html", erro=erro)

        session["usuario_id"] = usuario["id"]
        session["username"] = usuario["username"]
        return redirect(url_for("routes.agenda"))

    return render_template("login.html", erro=erro)


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("routes.login"))


@bp.route("/agenda")
def agenda():
    if "usuario_id" not in session:
        return redirect(url_for("routes.login"))
    return render_template("agenda.html", username=session.get("username"))


@bp.route("/api/agendamentos")
def api_agendamentos():
    """
    Proxy interno: a aplicação (backend) faz a requisição HTTP para a API
    de agendamentos (que pode ser a mockada, rodando em outro container) e
    devolve os dados tratados para o front-end (Tabulator).
    """
    if "usuario_id" not in session:
        return jsonify({"erro": "Não autenticado."}), 401

    mock_api_url = current_app.config["MOCK_API_URL"]
    simular = request.args.get("simular")
    params = {"simular": simular} if simular else {}

    try:
        resposta = requests.get(mock_api_url, params=params, timeout=5)
    except requests.exceptions.RequestException:
        logger.exception("Falha ao conectar com a API de agendamentos.")
        return (
            jsonify(
                {
                    "erro": "A API de agendamentos está indisponível no momento. "
                    "Tente novamente em instantes."
                }
            ),
            503,
        )

    if resposta.status_code != 200:
        logger.warning(
            "API de agendamentos retornou status %s", resposta.status_code
        )
        return (
            jsonify(
                {
                    "erro": "A API de agendamentos retornou um erro. "
                    "Tente novamente mais tarde."
                }
            ),
            502,
        )

    try:
        dados = resposta.json()
    except ValueError:
        logger.exception("Resposta da API não é um JSON válido.")
        return jsonify({"erro": "Resposta inválida recebida da API."}), 502

    if not isinstance(dados, list):
        logger.warning("Resposta da API não é uma lista de agendamentos.")
        return jsonify({"erro": "Formato de dados inesperado recebido da API."}), 502

    if len(dados) == 0:
        return jsonify([])

    registros_validos = []
    for registro in dados:
        if not isinstance(registro, dict):
            continue
        campos_ausentes = [c for c in CAMPOS_OBRIGATORIOS if c not in registro]
        if campos_ausentes:
            logger.warning(
                "Registro descartado por campos ausentes: %s", campos_ausentes
            )
            continue
        registros_validos.append(registro)

    return jsonify(registros_validos)
