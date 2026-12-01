from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.transaction import TransactionCreate


def test_transaction_create_accepts_valid_input():
    transaction = TransactionCreate.model_validate(
        {
            "amount": "125.50",
            "description": " Groceries ",
            "occurred_at": "2026-11-14T10:00:00+02:00",
            "category": "Groceries",
        }
    )

    assert isinstance(transaction.amount, Decimal)
    assert transaction.amount == Decimal("125.50")
    assert transaction.description == "Groceries"
    assert transaction.occurred_at.isoformat() == "2026-11-14T10:00:00+02:00"
    assert transaction.currency == "ZAR"
    assert transaction.category == "Groceries"
    assert transaction.kind == "expense"


@pytest.mark.parametrize(
    "amount", [125.5, 125, True, "0", "-1", "1.001", "NaN", "Infinity", "1000000000000.00"]
)
def test_transaction_create_rejects_invalid_amount(amount: object):
    with pytest.raises(ValidationError) as caught:
        TransactionCreate.model_validate(
            {
                "amount": amount,
                "description": "Groceries",
                "occurred_at": "2026-11-14T10:00:00+02:00",
                "category": "Groceries",
                "kind": "expense",
            }
        )

    assert caught.value.error_count() == 1
    assert caught.value.errors()[0]["loc"] == ("amount",)


def test_transaction_create_requires_occurred_at():
    with pytest.raises(ValidationError) as caught:
        TransactionCreate.model_validate(
            {
                "amount": "125.50",
                "description": "Groceries",
                "category": "Groceries",
                "kind": "expense",
            }
        )

    assert caught.value.errors()[0]["loc"] == ("occurred_at",)


def test_transaction_create_requires_timezone():
    with pytest.raises(ValidationError) as caught:
        TransactionCreate.model_validate(
            {
                "amount": "125.50",
                "description": "Groceries",
                "category": "Groceries",
                "kind": "expense",
                "occurred_at": "2026-11-14T10:00:00",
            }
        )

    assert caught.value.errors()[0]["loc"] == ("occurred_at",)


def test_transaction_create_rejects_user_id():
    with pytest.raises(ValidationError) as caught:
        TransactionCreate.model_validate(
            {
                "amount": "125.50",
                "description": "Groceries",
                "category": "Groceries",
                "kind": "expense",
                "occurred_at": "2026-11-14T10:00:00+02:00",
                "user_id": 123,
            }
        )

    assert caught.value.errors()[0]["loc"] == ("user_id",)


def test_transaction_create_rejects_spaces():
    with pytest.raises(ValidationError) as caught:
        TransactionCreate.model_validate(
            {
                "amount": "125.50",
                "description": " ",
                "category": "Groceries",
                "kind": "expense",
                "occurred_at": "2026-11-14T10:00:00+02:00",
            }
        )

    assert caught.value.errors()[0]["loc"] == ("description",)
