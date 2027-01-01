from datetime import date

from wealth_tracker.api.analytics import compute


def row(month, value, deposit):
    return {"month": month, "value": value, "deposit": deposit, "instrument": "X",
            "locked": False, "sub": "Aktien", "category": "Anlagen", "liability": False}


def test_returns_and_breakdown():
    rows = [row(date(2025, 1, 31), 100, 100), row(date(2026, 1, 31), 110, 0)]
    result = compute(rows, [])
    position = result["positions"][0]
    assert position["gain"] == 10
    assert round(position["annual_pct"]) == 10
    assert result["breakdown"]["sector"] == [{"name": "Nicht verfügbar", "value": 110}]
