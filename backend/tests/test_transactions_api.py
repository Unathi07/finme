import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.main import app


@pytest.fixture
def client():
    engine = create_engine(settings.database_url)
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    app.dependency_overrides[get_db] = lambda: session
    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.pop(get_db, None)
        session.close()
        transaction.rollback()
        connection.close()
        engine.dispose()


def test_transaction_lifecycle(client):
    payload = {
        "amount": "125.50",
        "description": " Groceries ",
        "occurred_at": "2026-11-14T10:00:00+02:00",
        "category": "Food",
    }
    response = client.post("/api/v1/transactions", json=payload)
    assert response.status_code == 201, response.text
    saved = response.json()
    assert saved["amount"] == "125.50"
    assert saved["description"] == "Groceries"
    url = f"/api/v1/transactions/{saved['id']}"
    assert client.get(url).json() == saved
    assert saved in client.get("/api/v1/transactions?limit=100").json()
    payload["amount"] = "200.00"
    assert client.put(url, json=payload).json()["amount"] == "200.00"
    assert client.delete(url).status_code == 204
    for method in (client.get, client.delete):
        assert method(url).status_code == 404
    assert client.put(url, json=payload).status_code == 404


def test_transaction_validation(client):
    assert client.post("/api/v1/transactions", json={}).status_code == 422
    assert client.get("/api/v1/transactions?limit=101").status_code == 422
    assert client.get("/api/v1/transactions?offset=-1").status_code == 422


def test_transactions_disabled_outside_development(client, monkeypatch):
    monkeypatch.setattr(settings, "app_env", "production")
    assert client.get("/api/v1/transactions").status_code == 503


def test_partial_update(client):
    payload = {
        "amount": "10.00",
        "description": "Bus",
        "category": "Travel",
        "occurred_at": "2026-11-14T10:00:00Z",
    }
    saved = client.post("/api/v1/transactions", json=payload).json()
    url = f"/api/v1/transactions/{saved['id']}"
    response = client.patch(url, json={"description": "Taxi"})
    assert response.status_code == 200
    assert response.json()["description"] == "Taxi"
    assert response.json()["amount"] == "10.00"
    assert client.patch(url, json={"category": None}).status_code == 422
    assert client.patch(url, json={"amount": 12}).status_code == 422
    assert client.patch(url, json={"user_id": 1}).status_code == 422
