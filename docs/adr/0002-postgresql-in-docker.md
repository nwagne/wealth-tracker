# ADR 0002: PostgreSQL in Docker

**Status:** Akzeptiert

## Kontext
Die Datenbank soll reproduzierbar und selbstgehostet sein.

## Entscheidung
PostgreSQL 17 per Docker Compose statt Supabase.

## Konsequenzen
Docker Desktop muss laufen, Backups sind selbst zu organisieren.

## Alternativen
Supabase, native Installation, SQLite.
