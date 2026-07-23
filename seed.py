"""
Script de seed: cria as tabelas (se necessário) e insere o usuário de teste.

Uso:
    python seed.py

Credenciais criadas:
    usuário: admin
    e-mail:  admin@timesaver.com
    senha:   admin123
"""

from werkzeug.security import generate_password_hash

from app.db import get_connection, init_db

USUARIO_TESTE = {
    "username": "admin",
    "email": "admin@timesaver.com",
    "senha": "admin123",
}


def seed():
    init_db()
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM usuarios WHERE username = ?", (USUARIO_TESTE["username"],)
    )
    existente = cursor.fetchone()

    if existente:
        print("Usuário de teste já existe. Nenhuma ação necessária.")
    else:
        senha_hash = generate_password_hash(USUARIO_TESTE["senha"])
        cursor.execute(
            "INSERT INTO usuarios (username, email, senha_hash) VALUES (?, ?, ?)",
            (USUARIO_TESTE["username"], USUARIO_TESTE["email"], senha_hash),
        )
        conn.commit()
        print("Usuário de teste criado com sucesso:")
        print(f"  usuário: {USUARIO_TESTE['username']}")
        print(f"  e-mail:  {USUARIO_TESTE['email']}")
        print(f"  senha:   {USUARIO_TESTE['senha']}")

    conn.close()


if __name__ == "__main__":
    seed()
