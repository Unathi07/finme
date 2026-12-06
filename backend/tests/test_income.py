from decimal import Decimal

import pytest

URL = "/api/v1/income"


def make_income(client, **overrides):
    payload = {
        "source": "Sample Salary",
        "amount": "5000.00",
        "recieved_on": "2023-01-15",
        "notes": "Fictional Data",
    }
    payload.update(overrides)
    return client.post(URL, json=payload)


def test_create_income_returns_201_and_decimal_string(client):
    response = make_income(client)
    assert response.status_code == 201
    body = response.json()
    assert body["id"] >= 1
    assert body["source"] == "Sample Salary"
    assert body["amount"] == "15000.00"
    assert body["currency"] == "ZAR"
    assert body["received_on"] == "2026-11-01"


def test_amounts_are_exact_decimals(client):
    first = make_income(client, amount="0.10").json()
    second = make_income(client, amount="0.20").json()
    assert Decimal(first["amount"]) + Decimal(second["amount"]) == Decimal("0.30")


def test_list_income_newest_first(client):
    make_income(client, source="Older", received_on="2026-10-01")
    make_income(client, source="Newer", received_on="2026-11-01")
    response = client.get(URL)
    assert response.status_code == 200
    assert [row["source"] for row in response.json()] == ["Newer", "Older"]


def test_get_income_by_id(client):
    created = make_income(client).json()
    response = client.get(f"{URL}/{created['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_patch_updates_only_sent_fields(client):
    created = make_income(client).json()
    response = client.patch(f"{URL}/{created['id']}", json={"amount": "15500.50"})
    assert response.status_code == 200
    body = response.json()
    assert body["amount"] == "15500.50"
    assert body["source"] == "Sample Salary"


def test_delete_income_then_404(client):
    created = make_income(client).json()
    assert client.delete(f"{URL}/{created['id']}").status_code == 204
    assert client.get(f"{URL}/{created['id']}").status_code == 404
    assert client.delete(f"{URL}/{created['id']}").status_code == 404


@pytest.mark.parametrize(
    "overrides",
    [
        {"amount": "-5.00"},
        {"amount": "0"},
        {"amount": "10.999"},
        {"amount": "abc"},
        {"source": ""},
        {"source": "   "},
        {"currency": "zar"},
        {"received_on": "not-a-date"},
        {"id": 99},
    ],
)
def test_create_rejects_invalid_input(client, overrides):
    response = make_income(client, **overrides)
    assert response.status_code == 422


def test_create_rejects_missing_source(client):
    response = client.post(URL, json={"amount": "10.00", "received_on": "2026-11-01"})
    assert response.status_code == 422


@pytest.mark.parametrize("field", ["source", "amount", "currency", "received_on"])
def test_patch_rejects_null_required_fields(client, field):
    created = make_income(client).json()
    response = client.patch(f"{URL}/{created['id']}", json={field: None})
    assert response.status_code == 422


def test_unknown_id_returns_404(client):
    assert client.get(f"{URL}/999999").status_code == 404
    assert client.patch(f"{URL}/999999", json={"notes": "x"}).status_code == 404
    assert client.delete(f"{URL}/999999").status_code == 404


def test_invalid_id_and_paging_return_422(client):
    assert client.get(f"{URL}/0").status_code == 422
    assert client.get(URL, params={"limit": 501}).status_code == 422
    assert client.get(URL, params={"offset": -1}).status_code == 422


def test_not_found_does_not_leak_internals(client):
    response = client.get(f"{URL}/999999")
    assert response.json() == {"detail": "Income not found"}
