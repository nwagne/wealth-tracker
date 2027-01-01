# ADR 0007: Fondsdaten als CSV

**Status:** Akzeptiert

## Kontext
Wir haben keine einheitliche Schnittstelle für alle Fonds.

## Entscheidung
Gewichte mit Stichtag und Quelle in einer versionierten CSV; Warnung nach 100 Tagen.

## Konsequenzen
Manuelle Pflege.

## Alternativen
Live-Abfrage, Scraping bei jedem Start.
