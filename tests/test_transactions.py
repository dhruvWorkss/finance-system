from tests.conftest import register_and_login


def _create_txn(client, headers, **overrides):
    data = {
        "amount": 100,
        "type": "income",
        "category": "salary",
        "date": "2026-01-15",
        "description": "Test",
        **overrides,
    }
    return client.post("/api/transactions/", json=data, headers=headers)


def test_create_transaction_admin(client):
    headers = register_and_login(client, "txnadmin", "admin")
    resp = _create_txn(client, headers)
    assert resp.status_code == 201
    assert resp.json()["amount"] == 100


def test_create_transaction_viewer_forbidden(client):
    headers = register_and_login(client, "txnviewer", "viewer")
    resp = _create_txn(client, headers)
    assert resp.status_code == 403


def test_list_transactions(client):
    headers = register_and_login(client, "listadmin", "admin")
    _create_txn(client, headers)
    _create_txn(client, headers, amount=200, type="expense", category="rent")

    resp = client.get("/api/transactions/", headers=headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_filter_by_type(client):
    headers = register_and_login(client, "filteradmin", "admin")
    _create_txn(client, headers, type="income")
    _create_txn(client, headers, type="expense", category="rent")

    resp = client.get("/api/transactions/?type=income", headers=headers)
    assert all(t["type"] == "income" for t in resp.json())


def test_viewer_cannot_use_advanced_filters(client):
    admin_h = register_and_login(client, "filtadm", "admin")
    viewer_h = register_and_login(client, "filtview", "viewer")
    _create_txn(client, admin_h)

    assert client.get("/api/transactions/?category=salary", headers=viewer_h).status_code == 403
    # But type filter is allowed
    assert client.get("/api/transactions/?type=income", headers=viewer_h).status_code == 200


def test_update_transaction(client):
    headers = register_and_login(client, "updadmin", "admin")
    txn_id = _create_txn(client, headers).json()["id"]

    resp = client.put(f"/api/transactions/{txn_id}", json={"amount": 999}, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["amount"] == 999


def test_delete_transaction(client):
    headers = register_and_login(client, "deladmin", "admin")
    txn_id = _create_txn(client, headers).json()["id"]

    assert client.delete(f"/api/transactions/{txn_id}", headers=headers).status_code == 204
    assert client.get(f"/api/transactions/{txn_id}", headers=headers).status_code == 404


def test_validation_errors(client):
    headers = register_and_login(client, "valadmin", "admin")
    # Missing required fields
    resp = client.post("/api/transactions/", json={}, headers=headers)
    assert resp.status_code == 422

    # Negative amount
    resp = _create_txn(client, headers, amount=-50)
    assert resp.status_code == 422


def test_export_csv(client):
    headers = register_and_login(client, "expadmin", "admin")
    _create_txn(client, headers)

    analyst_h = register_and_login(client, "expanalyst", "analyst")
    resp = client.get("/api/transactions/export?format=csv", headers=analyst_h)
    assert resp.status_code == 200
    assert "text/csv" in resp.headers["content-type"]


def test_export_json(client):
    headers = register_and_login(client, "ejadmin", "admin")
    _create_txn(client, headers)

    resp = client.get("/api/transactions/export?format=json", headers=headers)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)
