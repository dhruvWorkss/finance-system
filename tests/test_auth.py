from tests.conftest import register_and_login


def test_register(client):
    resp = client.post("/api/auth/register", json={
        "username": "newuser",
        "email": "new@test.com",
        "password": "password123",
    })
    assert resp.status_code == 201
    assert resp.json()["username"] == "newuser"
    assert resp.json()["role"] == "viewer"


def test_register_duplicate(client):
    client.post("/api/auth/register", json={"username": "dup", "email": "dup@test.com", "password": "password123"})
    resp = client.post("/api/auth/register", json={"username": "dup", "email": "dup2@test.com", "password": "password123"})
    assert resp.status_code == 400


def test_login_success(client):
    client.post("/api/auth/register", json={"username": "loginuser", "email": "login@test.com", "password": "password123"})
    resp = client.post("/api/auth/login", json={"username": "loginuser", "password": "password123"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_login_wrong_password(client):
    client.post("/api/auth/register", json={"username": "user2", "email": "u2@test.com", "password": "password123"})
    resp = client.post("/api/auth/login", json={"username": "user2", "password": "wrong"})
    assert resp.status_code == 401


def test_me(client):
    headers = register_and_login(client, "meuser", "viewer")
    resp = client.get("/api/auth/me", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["username"] == "meuser"


def test_list_users_admin_only(client):
    viewer_headers = register_and_login(client, "viewer1", "viewer")
    admin_headers = register_and_login(client, "admin1", "admin")

    assert client.get("/api/users/", headers=viewer_headers).status_code == 403
    assert client.get("/api/users/", headers=admin_headers).status_code == 200


def test_update_role(client):
    admin_headers = register_and_login(client, "roleadmin", "admin")
    register_and_login(client, "target", "viewer")

    users = client.get("/api/users/", headers=admin_headers).json()
    target = [u for u in users if u["username"] == "target"][0]

    resp = client.patch(f"/api/users/{target['id']}/role", json={"role": "analyst"}, headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["role"] == "analyst"
