"""
Módulo responsável pela conexão e inicialização do banco de dados SQLite.
"""

import os
import sqlite3

DATABASE_PATH = os.environ.get("DATABASE_PATH", "agenda.db")


def get_connection():
    """Abre uma conexão com o banco SQLite, retornando linhas como dicionários."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Cria as tabelas necessárias caso ainda não existam."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            senha_hash TEXT NOT NULL
        )
        """
    )

    conn.commit()
    conn.close()
