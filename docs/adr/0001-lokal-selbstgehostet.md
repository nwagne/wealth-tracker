# ADR 0001: Lokal selbst hosten, ohne Login

**Status:** Akzeptiert

## Kontext
Finanzdaten dürfen für niemand sonst abrufbar sein.

## Entscheidung
Alle Dienste laufen auf dem eigenen Rechner, Datenbank nur an 127.0.0.1.

## Konsequenzen
Keine Cloudkosten. Vor jeder Netzwerkfreigabe sind Authentisierung und HTTPS nötig.

## Alternativen
Cloud-Hosting, Supabase.
