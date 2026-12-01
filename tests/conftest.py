from datetime import timedelta
import os
from sqlalchemy import event

import pytest

from app import create_app
from app.extensions import db
from app.models.user import Usuario
from app.utils.passwords import PasswordHasher


@pytest.fixture()
def app():
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": os.getenv("TEST_DATABASE_URI", "sqlite:///:memory:"),
            "JWT_SECRET_KEY": "test-secret-key-at-least-32-bytes-long",
            "JWT_ACCESS_TOKEN_EXPIRES": timedelta(seconds=3600),
            "DEFAULT_RESET_PASSWORD": "Trocar@123",
        }
    )

    with app.app_context():
        if db.engine.dialect.name == 'sqlite':
            @event.listens_for(db.engine, 'connect')
            def enable_foreign_keys(connection, record):
                connection.execute('PRAGMA foreign_keys=ON')
        else:
            # Proteção: somente banco separado com sufixo _test, explicitamente autorizado.
            assert db.engine.url.database.endswith('_test')
            assert os.getenv('ALLOW_TEST_DB_RESET') == '1'
            db.drop_all()
        db.create_all()
        admin = Usuario(
            email="admin@test.local",
            nome="Admin Teste",
            tipo="admin",
            senha_hash=PasswordHasher.hash("Admin@123"),
        )
        autor = Usuario(
            email="autor@test.local",
            nome="Autor Teste",
            tipo="autor",
            senha_hash=PasswordHasher.hash("Autor@123"),
        )
        db.session.add_all([admin, autor])
        db.session.commit()
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def login(client, email, senha):
    response = client.post("/api/v1/auth/login", json={"email": email, "senha": senha})
    return response


@pytest.fixture()
def admin_token(client):
    response = login(client, "admin@test.local", "Admin@123")
    return response.get_json()["token"]


@pytest.fixture()
def autor_token(client):
    response = login(client, "autor@test.local", "Autor@123")
    return response.get_json()["token"]
