import csv
from datetime import date
from pathlib import Path

from fastapi import APIRouter
from sqlalchemy import select

from wealth_tracker.db import SessionLocal
from wealth_tracker.models import Category, Entry, Subcategory

router = APIRouter()
CSV = Path(__file__).resolve().parents[3] / "data" / "fonds_breakdown.csv"
REGIONS = {"United States": "Nordamerika", "Canada": "Nordamerika", "Japan": "Pazifik",
           "United Kingdom": "Europa", "Switzerland": "Europa", "France": "Europa",
           "Germany": "Europa", "Taiwan": "Emerging Markets", "China": "Emerging Markets",
           "South Korea": "Pazifik", "Luxembourg": "Europa", "India": "Emerging Markets",
           "Brazil": "Emerging Markets", "Crypto": "Crypto"}


def xirr(flows: list[tuple[date, float]]) -> float | None:
    """Annualisierte, geldgewichtete Rendite per Intervallhalbierung."""
    if not flows or (flows[-1][0] - flows[0][0]).days < 180:
        return None

    def npv(rate):
        return sum(v / (1 + rate) ** ((d - flows[0][0]).days / 365) for d, v in flows)

    low, high = -0.99, 10.0
    if npv(low) * npv(high) > 0:
        return None
    for _ in range(100):
        mid = (low + high) / 2
        low, high = (mid, high) if npv(low) * npv(mid) > 0 else (low, mid)
    return mid


def performance(rows: list[dict], until: date) -> dict:
    rows = [r for r in rows if r["month"] <= until]
    value = sum(r["value"] for r in rows if r["month"] == until)
    paid = sum(r["deposit"] for r in rows)
    flows = [(r["month"], -r["deposit"]) for r in sorted(rows, key=lambda r: r["month"]) if r["deposit"]]
    return {"value": value, "paid": paid, "gain": value - paid,
            "return_pct": (value / paid - 1) * 100 if paid > 0 else None,
            "annual_pct": None if (a := xirr(flows + [(until, value)])) is None else a * 100}


def compute(rows: list[dict], fund_rows: list[dict]) -> dict:
    months = sorted({r["month"] for r in rows})
    # Renditen nur für Anlagen mit erfassten Einzahlungen (sonst z. B. Festgeld verfälscht)
    tracked = {r["instrument"] for r in rows if r["category"] == "Anlagen" and r["deposit"]}
    invested = [r for r in rows if r["category"] == "Anlagen" and r["instrument"] in tracked]
    history = []
    for m in months:
        now = [r for r in rows if r["month"] == m]
        debt = sum(r["value"] for r in now if r["liability"])
        locked = sum(r["value"] for r in now if r["locked"] and not r["liability"])
        free = sum(r["value"] for r in now if not r["locked"] and not r["liability"])
        allocation, balance = {}, {}
        for r in now:
            group = "Passiva" if r["liability"] else "Vorsorge" if r["locked"] else "Freies Vermögen"
            key = (group, f'{r["sub"]} ({r["category"]})')
            balance[key] = balance.get(key, 0) + r["value"]
            if not r["liability"] and r["sub"] != "Pensionskasse":
                name = "Liquidität" if r["category"] == "Liquide Mittel" else r["sub"]
                allocation[name] = allocation.get(name, 0) + r["value"]
        history.append({
            "month": m.isoformat(), "vorsorge": locked, "frei": free, "total": locked + free - debt,
            "balance": [{"group": g, "name": n, "value": v} for (g, n), v in balance.items()],
            "allocation": [{"name": n, "value": v} for n, v in allocation.items() if v],
            **{f"inv_{k}": v for k, v in performance(invested, m).items()},
        })

    positions, breakdown, as_of = [], {d: {} for d in ("region", "country", "company", "sector")}, {}
    latest = months[-1] if months else None
    for name in sorted({r["instrument"] for r in invested if r["month"] == latest}):
        p = {"instrument": name, **performance([r for r in invested if r["instrument"] == name], latest)}
        positions.append(p)
        for dim, result in breakdown.items():
            source = "country" if dim == "region" else dim
            weights = [f for f in fund_rows if f["instrument"] == name and f["dimension"] == source]
            if weights:
                as_of[name] = min(f["as_of"] for f in weights)
            for f in weights or [{"name": "Nicht verfügbar", "weight_pct": 100}]:
                label = f["name"]
                if dim == "region" and label != "Nicht verfügbar":
                    label = REGIONS.get(label, "Other")
                result[label] = result.get(label, 0) + p["value"] * float(f["weight_pct"]) / 100

    def top(data, n=10):
        rest = data.pop("Other", 0)
        items = sorted(data.items(), key=lambda x: -x[1])
        rest += sum(v for _, v in items[n:])
        return [{"name": k, "value": round(v, 2)} for k, v in items[:n] + ([("Other", rest)] if rest else [])]

    return {"history": history, "positions": positions, "as_of": as_of,
            "breakdown": {d: top(v) for d, v in breakdown.items()}}


@router.get("/analytics")
def analytics() -> dict:
    query = (select(Entry, Subcategory.name, Category.name, Category.is_liability)
             .join(Subcategory, Entry.subcategory_id == Subcategory.id)
             .join(Category, Subcategory.category_id == Category.id))
    with SessionLocal() as session:
        rows = [{"month": e.month_end, "value": float(e.market_value_chf), "deposit": float(e.deposit_chf),
                 "instrument": e.instrument, "locked": e.is_locked, "sub": sub, "category": cat,
                 "liability": debt} for e, sub, cat, debt in session.execute(query)]
    with CSV.open(encoding="utf-8-sig") as f:
        return compute(rows, list(csv.DictReader(f)))
