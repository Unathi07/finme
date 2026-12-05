from app.core.config import settings

PATH = "/api/v1/income"
ENTRY = {"source": "Demo tutoring", "amount": "125.50", "received_on": "2026-12-01"}


def test_income_lifecycle(client):
    response = client.post(PATH, json=ENTRY)
    assert response.status_code == 201
    row = response.json()
    assert row["amount"] == "125.50"
    assert row["currency"] == "ZAR"
    path = f"{PATH}/{row['id']}"
    assert client.get(path).json() == row
    assert client.get(PATH).json() == [row]
    assert client.patch(path, json={"notes": "Weekend"}).json()["notes"] == "Weekend"
    assert client.patch(path, json={"notes": None}).json()["notes"] is None
    assert client.patch(path, json={"source": None}).status_code == 422
    assert client.delete(path).status_code == 204
    assert client.get(path).status_code == 404


def test_invalid_income(client):
    assert client.post(PATH, json={**ENTRY, "amount": "-1"}).status_code == 422
    assert client.get(PATH).json() == []


def test_income_requires_development(client, monkeypatch):
    monkeypatch.setattr(settings, "app_env", "production")
    assert client.get(PATH).status_code == 503
    assert client.post(PATH, json=ENTRY).status_code == 503
