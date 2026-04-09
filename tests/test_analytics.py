from tests.conftest import register_and_login


def _seed(client, headers):
    txns = [
        {"amount": 5000, "type": "income", "category": "salary", "date": "2026-01-05"},
        {"amount": 3000, "type": "income", "category": "salary", "date": "2026-02-05"},
        {"amount": 1200, "type": "expense", "category": "rent", "date": "2026-01-01"},
        {"amount": 400, "type": "expense", "category": "groceries", "date": "2026-01-10"},
        {"amount": 200, "type": "expense", "category": "groceries", "date": "2026-02-12"},
    ]
    for t in txns:
        client.post("/api/transactions/", json=t, headers=headers)


def test_summary(client):
    admin_h = register_and_login(client, "sumadmin", "admin")
    _seed(client, admin_h)

    viewer_h = register_and_login(client, "sumviewer", "viewer")
    resp = client.get("/api/analytics/summary", headers=viewer_h)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_income"] == 8000
    assert data["total_expenses"] == 1800
    assert data["balance"] == 6200
    assert data["record_count"] == 5


def test_by_category_analyst(client):
    admin_h = register_and_login(client, "catadmin", "admin")
    _seed(client, admin_h)

    analyst_h = register_and_login(client, "catanalyst", "analyst")
    resp = client.get("/api/analytics/by-category", headers=analyst_h)
    assert resp.status_code == 200
    categories = {c["category"] for c in resp.json()}
    assert "salary" in categories
    assert "rent" in categories


def test_by_category_viewer_forbidden(client):
    viewer_h = register_and_login(client, "catviewer", "viewer")
    assert client.get("/api/analytics/by-category", headers=viewer_h).status_code == 403


def test_monthly(client):
    admin_h = register_and_login(client, "monadmin", "admin")
    _seed(client, admin_h)

    resp = client.get("/api/analytics/monthly", headers=admin_h)
    assert resp.status_code == 200
    months = [m["month"] for m in resp.json()]
    assert "2026-01" in months
    assert "2026-02" in months


def test_recent(client):
    admin_h = register_and_login(client, "recadmin", "admin")
    _seed(client, admin_h)

    viewer_h = register_and_login(client, "recviewer", "viewer")
    resp = client.get("/api/analytics/recent", headers=viewer_h)
    assert resp.status_code == 200
    assert len(resp.json()) <= 10
