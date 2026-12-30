import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from wealth_tracker.api.main import app, get_session
from wealth_tracker.db import Base
from wealth_tracker.models import Category, Currency, Subcategory


@pytest.fixture
def client():
    # eigene Testdatenbank im Speicher, deine echten Daten bleiben unberührt
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    with Session(engine) as s:
        s.add_all([Category(id=1, name="Anlagen", requires_instrument=True),
                   Subcategory(id=1, category_id=1, name="Aktien"), Currency(code="CHF")])
        s.commit()

    def override():
        with Session(engine) as s:
            yield s

    app.dependency_overrides[get_session] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


ENTRY = {"month_end": "2026-11-15", "subcategory_id": 1, "institution": "Bank",
         "instrument": "TEST123", "market_value_chf": "1000"}


def test_entries_are_summed_per_month(client):
    first = client.post("/entries", json=ENTRY)
    assert first.status_code == 201
    assert first.json()["month_end"] == "2026-11-30"
    client.post("/entries", json={**ENTRY, "market_value_chf": "500"})
    assert float(client.get("/net-worth").json()[0]["total"]) == 1500


def test_instrument_required(client):
    assert client.post("/entries", json={**ENTRY, "instrument": ""}).status_code == 422


def test_delete(client):
    entry_id = client.post("/entries", json=ENTRY).json()["id"]
    assert client.delete(f"/entries/{entry_id}").status_code == 204
    assert client.get("/entries").json() == []
