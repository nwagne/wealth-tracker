from sqlalchemy import select

from wealth_tracker.db import SessionLocal
from wealth_tracker.models import Category, Currency, Subcategory

CATEGORIES = {
    "Liquide Mittel": (False, False, [
        "Privatkonto", "Sparkonto", "3a Konto", "Pensionskasse",
        "Checks & Gutscheine", "Mietkautionskonto", "Sonstiges"]),
    "Anlagen": (True, False, [
        "Crypto", "Aktien", "Bonds", "Money Market Instruments",
        "Alternative Investments", "Immobilien", "Edelmetalle"]),
    "Verbindlichkeiten": (False, True, ["Kurzfristig", "Langfristig"]),
}

with SessionLocal() as session:
    if not session.scalar(select(Category)):
        for name, (instrument, liability, subs) in CATEGORIES.items():
            category = Category(
                name=name, requires_instrument=instrument, is_liability=liability
            )
            session.add(category)
            session.flush()
            session.add_all(Subcategory(category_id=category.id, name=s) for s in subs)
        session.add_all(Currency(code=c) for c in ["CHF", "EUR", "USD", "GBP"])
        session.commit()
    print("Seed abgeschlossen")
