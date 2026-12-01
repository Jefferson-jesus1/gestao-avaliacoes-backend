from app.extensions import db
from app.models.user import Usuario


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_admin_cria_usuario(client, admin_token):
    response = client.post(
        "/api/v1/usuarios",
        headers=auth(admin_token),
        json={
            "email": "novo@test.local",
            "nome": "Novo Autor",
            "tipo": "autor",
            "senha": "NovaSenha@123",
        },
    )
    assert response.status_code == 201
    body = response.get_json()
    assert body["email"] == "novo@test.local"
    assert "senha_hash" not in body


def test_autor_nao_cria_usuario(client, autor_token):
    response = client.post(
        "/api/v1/usuarios",
        headers=auth(autor_token),
        json={
            "email": "bloqueado@test.local",
            "nome": "Bloqueado",
            "tipo": "autor",
            "senha": "NovaSenha@123",
        },
    )
    assert response.status_code == 403


def test_email_duplicado(client, admin_token):
    response = client.post(
        "/api/v1/usuarios",
        headers=auth(admin_token),
        json={
            "email": "autor@test.local",
            "nome": "Duplicado",
            "tipo": "autor",
            "senha": "NovaSenha@123",
        },
    )
    assert response.status_code == 409


def test_listagem_e_paginacao_admin(client, admin_token):
    response = client.get(
        "/api/v1/usuarios?page=1&per_page=1",
        headers=auth(admin_token),
    )
    assert response.status_code == 200
    body = response.get_json()
    assert len(body["dados"]) == 1
    assert body["paginacao"]["por_pagina"] == 1
    assert body["paginacao"]["total_itens"] == 2


def test_autor_nao_lista_usuarios(client, autor_token):
    response = client.get("/api/v1/usuarios", headers=auth(autor_token))
    assert response.status_code == 403


def test_usuario_atualiza_apenas_a_si(client, autor_token, app):
    with app.app_context():
        autor = Usuario.query.filter_by(email="autor@test.local").first()
        autor_id = autor.id
        admin_id = Usuario.query.filter_by(email="admin@test.local").first().id

    ok = client.put(
        f"/api/v1/usuarios/{autor_id}",
        headers=auth(autor_token),
        json={"nome": "Autor Atualizado"},
    )
    assert ok.status_code == 200
    assert ok.get_json()["nome"] == "Autor Atualizado"

    proibido = client.put(
        f"/api/v1/usuarios/{admin_id}",
        headers=auth(autor_token),
        json={"nome": "Tentativa"},
    )
    assert proibido.status_code == 403


def test_usuario_nao_pode_alterar_tipo(client, autor_token, app):
    with app.app_context():
        autor_id = Usuario.query.filter_by(email="autor@test.local").first().id

    response = client.put(
        f"/api/v1/usuarios/{autor_id}",
        headers=auth(autor_token),
        json={"tipo": "admin"},
    )
    assert response.status_code == 400


def test_alteracao_senha_exige_senha_anterior(client, autor_token):
    response = client.patch(
        "/api/v1/usuarios/me/senha",
        headers=auth(autor_token),
        json={"senha_atual": "Errada@123", "nova_senha": "NovaSenha@456"},
    )
    assert response.status_code == 401


def test_alteracao_senha_com_sucesso(client, autor_token):
    response = client.patch(
        "/api/v1/usuarios/me/senha",
        headers=auth(autor_token),
        json={"senha_atual": "Autor@123", "nova_senha": "NovaSenha@456"},
    )
    assert response.status_code == 200

    login_novo = client.post(
        "/api/v1/auth/login",
        json={"email": "autor@test.local", "senha": "NovaSenha@456"},
    )
    assert login_novo.status_code == 200


def test_admin_reseta_senha(client, admin_token, app):
    with app.app_context():
        autor_id = Usuario.query.filter_by(email="autor@test.local").first().id

    response = client.patch(
        f"/api/v1/usuarios/{autor_id}/reset-senha",
        headers=auth(admin_token),
    )
    assert response.status_code == 200

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "autor@test.local", "senha": "Trocar@123"},
    )
    assert login.status_code == 200


def test_admin_nao_pode_excluir_a_si(client, admin_token, app):
    with app.app_context():
        admin_id = Usuario.query.filter_by(email="admin@test.local").first().id

    response = client.delete(
        f"/api/v1/usuarios/{admin_id}",
        headers=auth(admin_token),
    )
    assert response.status_code == 400


def test_admin_remove_usuario_sem_conteudo(client, admin_token, app):
    with app.app_context():
        extra = Usuario(
            email="remover@test.local",
            nome="Pode Remover",
            tipo="autor",
            senha_hash="hash-apenas-fixture",
        )
        db.session.add(extra)
        db.session.commit()
        extra_id = extra.id

    response = client.delete(
        f"/api/v1/usuarios/{extra_id}",
        headers=auth(admin_token),
    )
    assert response.status_code == 200

    with app.app_context():
        assert db.session.get(Usuario, extra_id) is None


def test_criar_usuario_corpo_nao_objeto(client, admin_token):
    response = client.post("/api/v1/usuarios", headers=auth(admin_token), json=[1])
    assert response.status_code == 400


def test_atualizar_nome_nulo_ou_nao_texto(client, autor_token, app):
    with app.app_context():
        autor_id = Usuario.query.filter_by(email="autor@test.local").first().id
    for valor in (None, 123):
        response = client.put(
            f"/api/v1/usuarios/{autor_id}",
            headers=auth(autor_token),
            json={"nome": valor},
        )
        assert response.status_code == 400


def test_alterar_senha_nova_senha_nao_texto(client, autor_token):
    response = client.patch(
        "/api/v1/usuarios/me/senha",
        headers=auth(autor_token),
        json={"senha_atual": "Autor@123", "nova_senha": 123},
    )
    assert response.status_code == 400
