# Solution Design: Wealth Tracker

## 1. Ziel und Umfang
Ablösung der Vermögensplanung in Google Sheets durch eine lokale Webapp. Nebenziele: Architektur, API-Design, DevOps und Entwicklung mit AI-Agenten lernen.

Anforderungen: monatliche Erfassung, mehrere Positionen pro Monat werden summiert, Kategorien und Währungen sind erweiterbar, Daten sind nur für den Besitzer zugänglich.

## 2. Architektur

```mermaid
flowchart LR
  B[Browser: React] -->|/api über Vite-Proxy| A[FastAPI]
  A --> D[(PostgreSQL in Docker)]
  C[fonds_breakdown.csv] --> A
  X[Excel-Export] -->|Import-Skript| D
```

## 3. Datenmodell

| Tabelle | Inhalt |
|---|---|
| `category` | Name, `requires_instrument`, `is_liability` |
| `subcategory` | gehört zu einer Kategorie |
| `currency` | Währungscode |
| `entry` | Monatsende, Sub-Kategorie, Broker/Bank, Instrument, Währung, Anzahl, Preis, Marktwert CHF, Einzahlung CHF, gebunden |

## 4. API

| Methode und Pfad | Zweck |
|---|---|
| `GET /health` | Lebenszeichen |
| `GET /options` | Auswahllisten |
| `GET, POST /entries` | lesen, erfassen |
| `PUT, DELETE /entries/{id}` | ändern, löschen |
| `POST /entries/copy` | Monat kopieren |
| `GET /net-worth` | Summen je Monat |
| `GET /analytics` | Daten der Dashboards |

## 5. Berechnungen
- **Reinvermögen** = freies Vermögen + Vorsorge − Verbindlichkeiten.
- **Veränderung, Sparrate:** letzter Monat, Year to date, 12 Monate. Veränderung = Reinvermögen ohne Pensionskasse gegenüber Periodenbeginn; Sparrate = Veränderung − Anlagerendite in CHF.
- **Allocation:** liquide Mittel zusammengefasst, Pensionskasse ausgeschlossen.
- **Rendite:** (Wert − Einzahlungen) / Einzahlungen, nur für Anlagen mit erfassten Einzahlungen.
- **Annualisiert:** XIRR, ab 180 Tagen Historie.
- **Breakdown:** Positionswert × Fondsgewicht. Ohne Daten: «Nicht verfügbar».

## 6. Bekannte Einschränkungen
- Kein Login, kein automatisches Backup.
- Marktwerte und Fondsdaten werden manuell gepflegt.
- Historie vor dem ersten Import gilt als im ersten Monat eingezahlt, was die annualisierte Rendite verzerrt.
- Verkäufe müssen als negative Einzahlung erfasst werden, sonst ist die Rendite falsch.
- Die Sparrate enthält Zinsen ohne erfasste Einzahlungen.
- Ein unvollständig erfasster Monat verfälscht die Kurven.
- Fondsgewichte sind der aktuelle Stand, ETF-Werte teils Indexgewichte.

## 7. Nächste Schritte
GitHub Actions, Backup-Automatisierung, Kursabfrage per API, Budget-Ansicht, Jira/Confluence-Integration, Agentenrollen in `agents/`.
