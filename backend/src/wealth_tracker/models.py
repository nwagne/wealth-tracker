from datetime import date
from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from wealth_tracker.db import Base


class Category(Base):
    __tablename__ = "category"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    requires_instrument: Mapped[bool] = mapped_column(default=False)
    is_liability: Mapped[bool] = mapped_column(default=False)


class Subcategory(Base):
    __tablename__ = "subcategory"
    __table_args__ = (UniqueConstraint("category_id", "name"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("category.id"))
    name: Mapped[str] = mapped_column(String(50))


class Currency(Base):
    __tablename__ = "currency"
    code: Mapped[str] = mapped_column(String(3), primary_key=True)


class Entry(Base):
    __tablename__ = "entry"
    id: Mapped[int] = mapped_column(primary_key=True)
    month_end: Mapped[date] = mapped_column(index=True)
    subcategory_id: Mapped[int] = mapped_column(ForeignKey("subcategory.id"))
    institution: Mapped[str] = mapped_column(String(100))
    instrument: Mapped[str | None] = mapped_column(String(30))
    currency_code: Mapped[str] = mapped_column(ForeignKey("currency.code"))
    quantity: Mapped[Decimal | None] = mapped_column(Numeric(20, 8))
    price: Mapped[Decimal | None] = mapped_column(Numeric(20, 8))
    market_value_chf: Mapped[Decimal] = mapped_column(Numeric(16, 2))
    deposit_chf: Mapped[Decimal] = mapped_column(Numeric(16, 2), default=0)
    is_locked: Mapped[bool] = mapped_column(default=False)
