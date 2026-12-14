# App-Regeln (Scope: app/)

Single Source ist `definitions/app/AGENTS.md`; verteilte Ziele führen die Kopie als `app/AGENTS.md` (Dev-Repo-Klammer: `definitions/app/AGENTS.md`).

## Aufbau

`server.py`, `static/`, `okf_bundle.py`, `meta.py`, `freigabe.py`, `status.py`, `kennung.py`, `slug.py`, `overview.py`, `sessions_api.py` und `tests/` (Ausarbeitung folgt in A59/P4).

## Start & Test

Start- und Testbefehl der App, u. a. `python3 -m pytest definitions/app/tests/ -q` (Ausarbeitung folgt).

## UI-Tests

DOM-Helfer und HTTP als Regelfall, `moli` nur für Szenarien (Ausarbeitung folgt).

## Schreibschutz

Schreibgrenzen der KI, u. a. `403` bei fremden Metadaten; Statuswechsel nur auf `Klarung`, `Geschlossen` oder `Offen` (Ausarbeitung folgt).

## Konventionen

Deutsche UI-Texte, `Frontmatter` als API-Vertrag, Testisolation (nie in `wissen/` schreiben); Ausarbeitung folgt.
