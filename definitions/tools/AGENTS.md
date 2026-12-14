# Werkzeug-Regeln (Scope: tools/)

Single Source ist `definitions/tools/AGENTS.md`; `tools/AGENTS.md` ist der byte-identische Spiegel und wird über `setup.sh` erneuert.

## Testbefehl

`python3 -m pytest definitions/tools/tests/ -q` — Testdatei-Basisnamen bleiben repo-weit eindeutig (pytest importiert über den Basisnamen).

## Werkzeuge

Modul→Zweck-Tabelle aller Werkzeuge (Ausarbeitung folgt in A59/P3).

## CLI-Kurzreferenz

Aufrufe und Exit-Codes für `session.py claim`, `tagesstart.py`, `telegram_send.py`, `qmd_wissen.py` und `graphify_setup.sh`; Sessions und Tagesstart in [docs/agents/tagesstart-sessions.md](docs/agents/tagesstart-sessions.md).
