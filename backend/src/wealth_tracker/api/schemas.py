import calendar
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class EntryIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    month_end: date
    subcategory_id: int
    institution: str = Field(min_length=1, max_length=100)
    instrument: str | None = Field(default=None, max_length=30)
    currency_code: str = "CHF"
    quantity: Decimal | None = Field(default=None, ge=0, max_digits=20, decimal_places=8)
    price: Decimal | None = Field(default=None, ge=0, max_digits=20, decimal_places=8)
    market_value_chf: Decimal = Field(ge=0, max_digits=16, decimal_places=2)
    deposit_chf: Decimal = Field(default=Decimal("0"), max_digits=16, decimal_places=2)
    is_locked: bool = False

    @field_validator("month_end")
    @classmethod
    def to_month_end(cls, value: date) -> date:
        return value.replace(day=calendar.monthrange(value.year, value.month)[1])


class EntryOut(EntryIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
