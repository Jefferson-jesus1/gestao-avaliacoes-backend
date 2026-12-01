def test_login_com_sucesso(client):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@test.local", "senha": "Admin@123"},
    )
    assert response.status_code == 200
    body = response.get_json()
    assert "token" in body
    assert body["usuario"]["tipo"] == "admin"
    assert "senha_hash" not in body["usuario"]


def test_login_senha_incorreta(client):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@test.local", "senha": "Errada@123"},
    )
    assert response.status_code == 401


def test_endpoint_protegido_sem_token(client):
    response = client.get("/api/v1/usuarios/me")
    assert response.status_code == 401


def test_login_exige_json(client):
    response = client.post(
        "/api/v1/auth/login",
        data="email=admin@test.local&senha=Admin@123",
        content_type="application/x-www-form-urlencoded",
    )
    assert response.status_code == 415


def test_login_email_nao_texto(client):
    response = client.post("/api/v1/auth/login", json={"email": 123, "senha": "x"})
    assert response.status_code == 400


def test_login_corpo_nao_objeto(client):
    response = client.post("/api/v1/auth/login", json=[1, 2])
    assert response.status_code == 400
