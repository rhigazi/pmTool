---
type: Task
title: "A55: Session-Namen in Registry und Sessions-Tabelle"
description: Die Sessions-Tabelle zeigt nur die technische Session-ID; ohne Namen ist keine Zuordnung möglich. Registry um ein optionales Namensfeld erweitern, Name in API/UI zuerst anzeigen (ID als Zusatz), Fallback auf die ID.
task_status: offen
phase: 2 Planung
priority: mittel
assigned_to: planner
feature: /features/session-kommunikation.md
welle: wellen/w3.md
owner: ai
aktuell: ""
---

# Ziel

In der Sessions-Tabelle der App steht in der ersten Spalte nur die technische Session-ID (`ses_…`). Damit lässt sich nicht zuordnen, welche Session an welcher Aufgabe arbeitet. Die Registry bekommt deshalb ein optionales Anzeigenamen-Feld; die Tabelle zeigt zuerst den Namen und darunter bzw. als Tooltip die ID. Fehlt ein Name (Altdaten), wird weiterhin die ID angezeigt.

Der Name kommt aus der Registry, nicht aus der OpenCode-Session-Datenbank – die App bleibt unabhängig von OpenCode-Interna.

# Akzeptanzkriterien

- **AK-1 (Registry):** Ein optionales Feld `name` wird in `wissen/sessions/s<id>.json` gespeichert. `session.py start --name "<Name>"` setzt bzw. aktualisiert ihn; ein erneutes `start` ohne `--name` lässt einen vorhandenen Namen unverändert. Ein eigener Befehl `session.py name <session-id> "<Name>"` aktualisiert den Namen einer registrierten Session. Ein leerer Name ist ein Eingabefehler.
- **AK-2 (Fallback):** Einträge ohne `name` bleiben gültig; `status`, API und UI zeigen dann die ID wie bisher.
- **AK-3 (Status-CLI):** `session.py status` zeigt Name und ID (z. B. „A54 – Master-Worker-Protokoll (ses_…)").
- **AK-4 (API):** `/api/sessions` liefert `name` je Eintrag (leerer String oder `null` bei Altdaten), `id` bleibt unverändert enthalten.
- **AK-5 (UI):** Die erste Spalte „Session" zeigt den Namen als Haupttext und die ID als kleinen Zusatz (z. B. zweite Zeile oder `title`). Spaltenreihenfolge und Aktionen bleiben unverändert; die Markierung „zu löschen markiert" funktioniert weiter.
- **AK-6 (Bestandsdaten):** Die vorhandenen Sessions (Master, A50, A51, A53, A54) bekommen sprechende Namen über den neuen Befehl.
- **AK-7 (Tests):** Registry-Roundtrip, Fallback bei Altdaten, Namensbefehl, API-Feld und UI-Darstellung sind getestet.
- **AK-8 (Abschluss):** Root-Suite grün, Spiegel erzeugt, Stand committed und gepusht.

# Testfälle (TDD, Vorschlag für den planner)

Testdateien: `definitions/tools/tests/test_session.py`, `definitions/app/tests/test_sessions_api.py`, `definitions/app/tests/test_sessions_ui.py`.

- **T1:** `start --name "A55 – Session-Namen"` → Registry enthält den Namen; zweites `start` ohne `--name` behält ihn.
- **T2:** `name <id> "Neuer Name"` → aktualisiert; leerer Name → Exit 2, Datei unverändert.
- **T3:** Registry ohne `name` → `status`/API/UI fallen auf die ID zurück.
- **T4:** `status` zeigt Name und ID.
- **T5:** API liefert `name` für benannte und unbenannte Einträge.
- **T6:** UI: erste Spalte zeigt Name + ID; Markierung „zu löschen markiert" bleibt sichtbar.
- **T7:** Unicode/Sonderzeichen (`–`, `ä`, `ö`) überleben JSON und Rendering.

# Betroffene Dateien (Vorschlag)

- `definitions/tools/session.py` und `definitions/tools/tests/test_session.py`
- `definitions/app/sessions_api.py` und `definitions/app/tests/test_sessions_api.py`
- `definitions/app/static/js/sessions.js`, ggf. `definitions/app/static/style.css`, und `definitions/app/tests/test_sessions_ui.py`
- `README.md`/`definitions/README.md` (Registry-Feld, Befehle)
- `wissen/features/session-kommunikation.md` (Zugehörige Aufgaben)

# Abhängigkeiten & Kontext

- Baut auf A49 (Sessions-Reiter) und A45 (Registry) auf.
- Kein OpenCode-Datenbankzugriff: Der Name ist Registry-Daten.
