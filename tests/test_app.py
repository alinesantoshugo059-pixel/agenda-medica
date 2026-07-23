"""
Testes automatizados da aplicação Agenda Médica.

Rodar com:
    pytest -v
"""

import os
import tempfile

import pytest
import responses

os.environ["MOCK_API_URL"] = "http://mock-api-teste/agendamentos"


@pytest.fixture
def app():
    db_fd, db_path = tempfile.mkstemp()
    os.environ["DATABASE_PATH"] = db_path

    from app import create_app
    from app.db import get_connection
    from werkzeug.security import generate_password_hash

    app = create_app()
    app.config.update({"TESTING": True})

    conn = get_connection()
    conn.execute(
        "INSERT INTO usuarios (username, email, senha_hash) VALUES (?, ?, ?)",
        ("admin", "admin@timesaver.com", generate_password_hash("admin123")),
    )
    conn.commit()
    conn.close()

    yield app

    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(app):
    return app.test_client()


def test_login_com_credenciais_invalidas(client):
    resposta = client.post(
        "/", data={"identificador": "admin", "senha": "senha-errada"}
    )
    assert resposta.status_code == 200
    assert "inválidos" in resposta.get_data(as_text=True)


def test_login_com_credenciais_validas_redireciona_para_agenda(client):
    resposta = client.post(
        "/", data={"identificador": "admin", "senha": "admin123"}
    )
    assert resposta.status_code == 302
    assert resposta.headers["Location"] == "/agenda"


def test_acesso_agenda_sem_login_redireciona(client):
    resposta = client.get("/agenda")
    assert resposta.status_code == 302


@responses.activate
def test_api_agendamentos_retorna_dados_quando_logado(client):
    client.post("/", data={"identificador": "admin", "senha": "admin123"})

    responses.add(
        responses.GET,
        "http://mock-api-teste/agendamentos",
        json=[
            {
                "paciente": "Teste",
                "cpf": "000.000.000-00",
                "medico": "Dr. Teste",
                "especialidade": "Clínica Geral",
                "data": "2026-08-01",
                "horario": "10:00",
                "convenio": "Particular",
                "status": "Confirmado",
            }
        ],
        status=200,
    )

    resposta = client.get("/api/agendamentos")
    assert resposta.status_code == 200
    dados = resposta.get_json()
    assert len(dados) == 1
    assert dados[0]["paciente"] == "Teste"


@responses.activate
def test_api_agendamentos_sem_resultados(client):
    client.post("/", data={"identificador": "admin", "senha": "admin123"})

    responses.add(
        responses.GET, "http://mock-api-teste/agendamentos", json=[], status=200
    )

    resposta = client.get("/api/agendamentos")
    assert resposta.status_code == 200
    assert resposta.get_json() == []


@responses.activate
def test_api_agendamentos_falha_da_api_externa(client):
    client.post("/", data={"identificador": "admin", "senha": "admin123"})

    responses.add(
        responses.GET,
        "http://mock-api-teste/agendamentos",
        json={"erro": "indisponível"},
        status=503,
    )

    resposta = client.get("/api/agendamentos")
    assert resposta.status_code == 502
    assert "erro" in resposta.get_json()


def test_busca_paciente_inexistente_nao_derruba_app(client):
    client.post("/", data={"identificador": "admin", "senha": "admin123"})
    resposta = client.get("/agenda")
    assert resposta.status_code == 200
