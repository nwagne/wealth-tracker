"""Importiert das Blatt 'Vermögen'. Ohne --commit wird nichts gespeichert."""
import argparse
import calendar
import re
from datetime import date, datetime
from decimal import Decimal

from openpyxl import load_workbook
from sqlalchemy import delete, select

from wealth_tracker.db import SessionLocal
from wealth_tracker.models import Category, Entry, Subcategory

LIQ, INV, DEBT = "Liquide Mittel", "Anlagen", "Verbindlichkeiten"

# Wertspalte, Kategorie, Sub-Kategorie, Broker/Bank, Instrument, gebunden, Einzahlungsspalte
MAPPING = [
    ("3a Liquidität", LIQ, "3a Konto", "ZKB Frankly", None, True, None),
    ("3a Anlagen", INV, "Aktien", "ZKB Frankly", "58848705", True, "3a Einzahlung"),
    ("Pensionskasse Ceyda", LIQ, "Pensionskasse", "ZKB Frankly (Freizügigkeit)", None, True, None),
    ("Pensionskasse Nicolas", LIQ, "Pensionskasse", "Julius Bär Pensionskasse", None, True, None),
    ("Liquidität", LIQ, "Sparkonto", "ZKB", None, False, None),
    ("Reka", LIQ, "Checks & Gutscheine", "ZKB", None, False, None),
    ("FTD", INV, "Money Market Instruments", "ZKB", "FTD", False, None),
    ("Anlagen (FTSE All-World)", INV, "Aktien", "Neon", "125615212", False,
     "Anlagen (FTSE All-World) Einzahlung"),
    ("Anlagen (MSCI EM)", INV, "Aktien", "Neon", "24209517", False,
     "Anlagen (MSCI EM) Einzahlung"),
    ("Crypto (Bitcoin)", INV, "Crypto", "Relai", "BTC", False,
     "Crypto (Bitcoin) Einzahlung"),
    ("gebundene Mittel", LIQ, "Mietkautionskonto", "UBS", None, False, None),
    ("kfr. Verbindlichkeiten", DEBT, "Kurzfristig", "Cornercard", None, False, None),
]


def norm(text) -> str:
    """Vereinheitlicht Schreibweisen der Spaltennamen."""
    name = " ".join(str(text or "").split()).lower()
    for old, new in (("analgen", "anlagen"), ("einzahlungen", "einzahlung"),
                     ("single stocks", "single stock"),
                     ("3a anlagen einzahlung", "3a einzahlung")):
        name = name.replace(old, new)
    return name


def number(value, where: str) -> Decimal:
    """Liest Zahlen und Text wie '23.706,00 €' (Betrag ist trotz € in CHF)."""
    if isinstance(value, str):
        text = re.sub(r"\s|€|CHF|Fr\.|'|’", "", value).replace("−", "-")
        if text in ("", "-", "–"):
            return Decimal("0")
        if not re.fullmatch(r"-?(\d{1,3}(\.\d{3})+|\d+)(,\d+)?", text):
            raise SystemExit(f"Keine lesbare Zahl in {where}")
        value = Decimal(text.replace(".", "").replace(",", "."))
    if value is None:
        return Decimal("0")
    return Decimal(str(value)).quantize(Decimal("0.01"))


def to_date(value):
    """Akzeptiert echte Datumswerte und Text wie '31.01.2025'."""
    if isinstance(value, str):
        try:
            return datetime.strptime(value.strip(), "%d.%m.%Y").date()
        except ValueError:
            return None
    if isinstance(value, datetime):
        return value.date()
    return value if isinstance(value, date) else None


def read(path: str) -> list[dict]:
    rows = list(load_workbook(path, data_only=True)["Vermögen"].iter_rows(values_only=True))
    # Zwei Kopfzeilen: die untere enthält die Spaltennamen
    start = next(
        (i for i, r in enumerate(rows) if norm("3a Liquidität") in [norm(c) for c in r]), None
    )
    if start is None:
        raise SystemExit("Kopfzeile mit '3a Liquidität' nicht gefunden")
    columns = {norm(name): i for i, name in enumerate(rows[start]) if name}
    if "datum" not in columns:  # 'Datum' steht evtl. in der oberen Kopfzeile
        above = [norm(c) for c in rows[start - 1]] if start else []
        columns["datum"] = above.index("datum") if "datum" in above else 0
    needed = ["Datum"] + [n for m in MAPPING for n in (m[0], m[6]) if n]
    missing = [n for n in needed if norm(n) not in columns]
    if missing:
        raise SystemExit(f"Spalten fehlen: {missing}")

    today = date.today()
    current_end = today.replace(day=calendar.monthrange(today.year, today.month)[1])
    result, seen, months = [], set(), set()
    for line, row in enumerate(rows[start + 1:], start + 2):
        day = to_date(row[columns["datum"]])
        if day is None:
            continue
        end = day.replace(day=calendar.monthrange(day.year, day.month)[1])
        if end > current_end:
            continue

        def get(name):
            return number(row[columns[norm(name)]], f"Zeile {line}, Spalte {name}")

        for col, category, sub, bank, instrument, locked, dep in MAPPING:
            value = get(col)
            deposit = get(dep) if dep else Decimal("0")
            # Erster Monat: bisher Einbezahltes aus der running-Spalte übernehmen
            if dep and col not in seen and (value or deposit):
                running = f"{dep} running"
                if norm(running) in columns:
                    deposit = get(running) or deposit
                seen.add(col)
            if category == DEBT:
                value = abs(value)
            elif value < 0:
                raise SystemExit(f"Negativer Wert in Zeile {line}, Spalte {col}")
            if not value and not deposit:
                continue
            if end in months and any(
                r["month_end"] == end and r["column"] == col for r in result
            ):
                raise SystemExit(f"Monat doppelt vorhanden: {end:%m.%Y}")
            months.add(end)
            result.append(dict(
                column=col, month_end=end, category=category, sub=sub,
                institution=bank, instrument=instrument, currency_code="CHF",
                market_value_chf=value, deposit_chf=deposit, is_locked=locked,
            ))
    return result


def report(data: list[dict]) -> None:
    print("Monat    |   Vorsorge |  Frei (ohne Kaution) |    Kaution |   Schulden")
    for month in sorted({r["month_end"] for r in data}):
        rows = [r for r in data if r["month_end"] == month]

        def total(condition):
            return sum((r["market_value_chf"] for r in rows if condition(r)), Decimal("0"))

        deposit = lambda r: r["sub"] == "Mietkautionskonto"
        print(
            f"{month:%m.%Y}  | {total(lambda r: r['is_locked']):>10} | "
            f"{total(lambda r: not r['is_locked'] and r['category'] != DEBT and not deposit(r)):>20} | "
            f"{total(deposit):>10} | {total(lambda r: r['category'] == DEBT):>10}"
        )


def save(data: list[dict], replace: bool) -> None:
    with SessionLocal() as session:
        ids = {
            (c, s): i for c, s, i in session.execute(
                select(Category.name, Subcategory.name, Subcategory.id)
                .join(Subcategory, Subcategory.category_id == Category.id))
        }
        months = {r["month_end"] for r in data}
        if session.scalar(select(Entry.id).where(Entry.month_end.in_(months)).limit(1)):
            if not replace:
                raise SystemExit("Es gibt schon Einträge in diesen Monaten. "
                                 "Mit --replace werden sie ersetzt.")
            session.execute(delete(Entry).where(Entry.month_end.in_(months)))
        for row in data:
            values = {k: v for k, v in row.items() if k not in ("column", "category", "sub")}
            session.add(Entry(subcategory_id=ids[(row["category"], row["sub"])], **values))
        session.commit()
    print(f"{len(data)} Einträge gespeichert")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    parser.add_argument("--commit", action="store_true")
    parser.add_argument("--replace", action="store_true")
    args = parser.parse_args()
    data = read(args.file)
    report(data)
    if args.commit:
        save(data, args.replace)
    else:
        print("Testlauf, nichts gespeichert.")
