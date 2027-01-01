# 💰 Wealth Tracker

Selbstgehostete Webapplikation zum Tracking des persönlichen Vermögens. Einmal pro Monatsende werden alle Positionen erfasst, daraus berechnet die App Bilanz, Entwicklung, Allocation und Renditen.

## Funktionen

- **Vermögen:** Vermögensbilanz und Vermögensentwicklung (Vorsorge, freies Vermögen, Reinvermögen), Veränderung, Anlagerendite und Sparrate (ohne Pensionskasse)
- **Asset Allocation:** Aufteilung (ohne Pensionskasse), Anlagevermögen vs. Einzahlungen, Renditeverlauf
- **Investment Breakdown:** Rendite je Anlage, Regionen, Länder, Firmen, Sektoren
- **Eingabe:** erfassen, bearbeiten, löschen, einzelne Einträge oder ganze Monate kopieren

## Technologien

React, Vite, Tailwind CSS, Recharts · FastAPI, SQLAlchemy, Alembic · PostgreSQL 17 in Docker

## Installation (Windows)

Voraussetzungen: Git, Python 3.13, Node.js LTS, Docker Desktop.

1. `.env.example` nach `.env` kopieren und ein eigenes Passwort setzen.
2. Einrichten:

```powershell
docker compose up -d
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
alembic upgrade head
python -m wealth_tracker.seed
cd ..\frontend
npm install
```

## Starten und Stoppen

`start.bat` doppelklicken, zum Beenden `stop.bat`.

| Dienst | Adresse |
|---|---|
| Web | http://localhost:5173 |
| API-Dokumentation | http://127.0.0.1:8000/docs |

## Tests

```powershell
cd backend
.venv\Scripts\Activate.ps1
pytest
```

## Daten

- **Monatsabschluss:** Eingabe → Monat kopieren → Werte und Einzahlungen anpassen.
- **Import aus Excel:** `python scripts\import_vermoegen.py <Datei.xlsx>` (Testlauf), mit `--commit` speichern.
- **Fondsdaten:** `backend/data/fonds_breakdown.csv`, Gewichte in Prozent mit Stichtag und Quelle.
- **Backup** (ausserhalb des Repositorys ablegen):

```powershell
docker compose exec db pg_dump -U wealth -f /tmp/backup.sql wealth
docker compose cp db:/tmp/backup.sql $HOME\Finanzen\backup.sql
```

## Datenschutz

Die App hat **kein Login** und ist nur für den Betrieb auf dem eigenen Rechner gedacht. Nicht im Netzwerk freigeben. Keine Finanzdaten, Backups oder `.env` committen.

## Dokumentation

- [Solution Design](docs/solution-design.md)
- [Architekturentscheidungen](docs/adr/README.md)

---

© 2025 Nicolas Wagner
