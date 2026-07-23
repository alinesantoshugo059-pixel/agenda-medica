"""
Application factory da aplicação "Agenda Médica".
"""

import os

from flask import Flask
from dotenv import load_dotenv

load_dotenv()


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "chave-de-desenvolvimento")
    app.config["MOCK_API_URL"] = os.environ.get(
        "MOCK_API_URL", "http://localhost:5001/agendamentos"
    )

    from app.db import init_db

    with app.app_context():
        init_db()

    from app.routes import bp as routes_bp

    app.register_blueprint(routes_bp)

    return app
