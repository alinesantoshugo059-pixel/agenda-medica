"""
Mock API de Agendamentos Médicos.

Este é um serviço Flask SEPARADO da aplicação principal, que simula uma API
externa de uma clínica/hospital. Ele expõe um único endpoint:

    GET /agendamentos

que retorna uma lista de agendamentos em JSON, cada um contendo:
paciente, cpf, medico, especialidade, data, horario, convenio, status.

Para fins de teste do tratamento de falhas exigido no desafio, este serviço
também aceita um parâmetro de query "simular" que força cenários de erro:

    GET /agendamentos?simular=vazio        -> retorna lista vazia
    GET /agendamentos?simular=indisponivel -> retorna erro 503
    GET /agendamentos?simular=invalido     -> retorna JSON malformado
    GET /agendamentos?simular=campos_faltando -> retorna registros com campos faltando
"""

from flask import Flask, jsonify, request

app = Flask(__name__)

AGENDAMENTOS = [
    {
        "paciente": "Maria Souza",
        "cpf": "111.111.111-11",
        "medico": "Dr. João Pereira",
        "especialidade": "Cardiologia",
        "data": "2026-07-25",
        "horario": "09:00",
        "convenio": "Unimed",
        "status": "Confirmado",
    },
    {
        "paciente": "Carlos Lima",
        "cpf": "222.222.222-22",
        "medico": "Dra. Ana Ribeiro",
        "especialidade": "Dermatologia",
        "data": "2026-07-25",
        "horario": "10:30",
        "convenio": "Bradesco Saúde",
        "status": "Pendente",
    },
    {
        "paciente": "Fernanda Alves",
        "cpf": "333.333.333-33",
        "medico": "Dr. João Pereira",
        "especialidade": "Cardiologia",
        "data": "2026-07-26",
        "horario": "14:00",
        "convenio": "Particular",
        "status": "Confirmado",
    },
    {
        "paciente": "Bruno Costa",
        "cpf": "444.444.444-44",
        "medico": "Dra. Camila Santos",
        "especialidade": "Ortopedia",
        "data": "2026-07-27",
        "horario": "08:15",
        "convenio": "SulAmérica",
        "status": "Cancelado",
    },
    {
        "paciente": "Juliana Martins",
        "cpf": "555.555.555-55",
        "medico": "Dra. Ana Ribeiro",
        "especialidade": "Dermatologia",
        "data": "2026-07-28",
        "horario": "16:45",
        "convenio": "Unimed",
        "status": "Confirmado",
    },
]


@app.route("/agendamentos", methods=["GET"])
def listar_agendamentos():
    simular = request.args.get("simular")

    if simular == "vazio":
        return jsonify([])

    if simular == "indisponivel":
        # Simula a API fora do ar (erro 503 - Service Unavailable)
        return jsonify({"erro": "Serviço temporariamente indisponível"}), 503

    if simular == "invalido":
        # Simula uma resposta que não é uma lista de agendamentos válida
        return jsonify({"mensagem": "formato inesperado"})

    if simular == "campos_faltando":
        # Simula registros com campos obrigatórios ausentes
        return jsonify(
            [
                {"paciente": "Registro Incompleto", "cpf": "999.999.999-99"},
            ]
        )

    return jsonify(AGENDAMENTOS)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
