# ADR 0004: Eine Tabelle für alle Positionen

**Status:** Akzeptiert

## Kontext
Liquide Mittel, Anlagen und Schulden haben ähnliche Felder.

## Entscheidung
Gemeinsame Tabelle `entry`; Kategorien und Währungen als Stammdaten.

## Konsequenzen
Neue Kategorien ohne Schemaänderung. Einige Felder bleiben je nach Kategorie leer.

## Alternativen
Getrennte Tabellen je Art.
