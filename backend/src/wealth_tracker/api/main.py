from calendar import monthrange
from collections.abc import Iterator
from datetime import date
from decimal import Decimal

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from wealth_tracker.api.schemas import EntryIn, EntryOut
from wealth_tracker.db import SessionLocal
from wealth_tracker.models import Category, Currency, Entry, Subcategory

app = FastAPI(title="Wealth Tracker")


def get_session() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session


def validated(data: EntryIn, session: Session) -> dict:
    sub = session.get(Subcategory, data.subcategory_id)
    if sub is None:
        raise HTTPException(422, "Unbekannte Sub-Kategorie")
    if session.get(Currency, data.currency_code) is None:
        raise HTTPException(422, "Unbekannte Währung")
    values = data.model_dump()
    if not session.get(Category, sub.category_id).requires_instrument:
        values["instrument"] = None
    elif not data.instrument:
        raise HTTPException(422, "Instrument (ISIN/Valor) fehlt")
    return values


def find(entry_id: int, session: Session) -> Entry:
    entry = session.get(Entry, entry_id)
    if entry is None:
        raise HTTPException(404, "Eintrag nicht gefunden")
    return entry


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/options")
def options(session: Session = Depends(get_session)) -> dict:
    subs = session.scalars(select(Subcategory).order_by(Subcategory.id)).all()
    return {
        "categories": [
            {
                "id": c.id,
                "name": c.name,
                "requires_instrument": c.requires_instrument,
                "subcategories": [
                    {"id": s.id, "name": s.name} for s in subs if s.category_id == c.id
                ],
            }
            for c in session.scalars(select(Category).order_by(Category.id))
        ],
        "currencies": list(session.scalars(select(Currency.code).order_by(Currency.code))),
    }


@app.get("/entries", response_model=list[EntryOut])
def list_entries(session: Session = Depends(get_session)):
    return session.scalars(select(Entry).order_by(Entry.month_end.desc(), Entry.id)).all()


@app.post("/entries", response_model=EntryOut, status_code=201)
def create_entry(data: EntryIn, session: Session = Depends(get_session)):
    entry = Entry(**validated(data, session))
    session.add(entry)
    session.commit()
    return entry


@app.put("/entries/{entry_id}", response_model=EntryOut)
def update_entry(entry_id: int, data: EntryIn, session: Session = Depends(get_session)):
    entry = find(entry_id, session)
    for key, value in validated(data, session).items():
        setattr(entry, key, value)
    session.commit()
    return entry


@app.delete("/entries/{entry_id}", status_code=204)
def delete_entry(entry_id: int, session: Session = Depends(get_session)) -> None:
    session.delete(find(entry_id, session))
    session.commit()


@app.get("/net-worth")
def net_worth(session: Session = Depends(get_session)) -> list[dict]:
    query = (
        select(Entry.month_end, Entry.market_value_chf, Entry.is_locked, Category.is_liability)
        .join(Subcategory, Entry.subcategory_id == Subcategory.id)
        .join(Category, Subcategory.category_id == Category.id)
        .order_by(Entry.month_end)
    )
    months: dict = {}
    for month, value, locked, liability in session.execute(query):
        row = months.setdefault(
            month, {k: Decimal("0") for k in ("frei", "vorsorge", "verbindlichkeiten")}
        )
        key = "verbindlichkeiten" if liability else "vorsorge" if locked else "frei"
        row[key] += value
    return [
        {"month_end": m, **r, "total": r["frei"] + r["vorsorge"] - r["verbindlichkeiten"]}
        for m, r in months.items()
    ]


from wealth_tracker.api.analytics import router  # noqa: E402

app.include_router(router)


@app.post("/entries/copy", status_code=201)
def copy_month(source: date, target: date, session: Session = Depends(get_session)) -> dict:
    target = target.replace(day=monthrange(target.year, target.month)[1])
    if session.scalar(select(Entry.id).where(Entry.month_end == target).limit(1)):
        raise HTTPException(409, "Im Zielmonat gibt es bereits Einträge")
    rows = session.scalars(select(Entry).where(Entry.month_end == source)).all()
    if not rows:
        raise HTTPException(404, "Im Quellmonat gibt es keine Einträge")
    for old in rows:
        values = {c.name: getattr(old, c.name) for c in Entry.__table__.columns if c.name != "id"}
        session.add(Entry(**{**values, "month_end": target, "deposit_chf": 0}))
    session.commit()
    return {"copied": len(rows)}
