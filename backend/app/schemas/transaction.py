from decimal import Decimal
from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator


class TransactionCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    amount: Decimal = Field(
        gt=0,
        max_digits=14,
        decimal_places=2,
        allow_inf_nan=False,
    )
    description: str = Field(min_length=1, max_length=200)
    currency: Literal["ZAR"] = "ZAR"
    occurred_at: AwareDatetime
    category: str = Field(min_length=1, max_length=50)
    kind: Literal["expense"] = "expense"

    @field_validator("amount", mode="before", json_schema_input_type=str)
    @classmethod
    def amount_must_be_text(cls, value: object) -> object:
        if not isinstance(value, str):
            raise ValueError('Amount must be a decimal string, such as "125.50".')  # noqa: TRY004
        return value
