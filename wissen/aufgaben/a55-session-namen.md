---
type: Task
title: "A55: Session-Namen in Registry und Sessions-Tabelle"
description: Die Sessions-Tabelle zeigt nur die technische Session-ID; ohne Namen ist keine Zuordnung möglich. Registry um ein optionales Namensfeld erweitern, Name in API/UI zuerst anzeigen (ID als Zusatz), Fallback auf die ID.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: mittel
assigned_to: planner
feature: /features/session-kommunikation.md
welle: wellen/w3.md
owner: ai
aktuell: ""
freigabe: true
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

# Feinplanung (TDD)

## P1: Registry-Feld `name` und CLI (`session.py`)

**Ziel:** Optionales Feld `name` im Registry-Eintrag; `start --name`, Befehl `name`,
Status-Anzeige Name + ID, Fallback auf die ID bei Altdaten.

**Dateien:** `definitions/tools/session.py`, `definitions/tools/tests/test_session.py`

**Testfälle (zuerst, rot):**
- **T1a:** `start --name "A55 – Session-Namen"` → Registry-JSON enthält `name`.
- **T1b:** zweites `start` ohne `--name` → vorhandener Name bleibt unverändert.
- **T1c:** `start --name "Neu"` erneut → Name wird aktualisiert.
- **T2a:** `name abc "Neuer Name"` → Registry enthält den neuen Namen.
- **T2b:** `name abc ""` und `name abc "   "` → Exit 2, Datei unverändert.
- **T2c:** `name unbekannt "X"` → Exit 2, keine Datei angelegt.
- **T3:** Altdaten-JSON ohne `name` → `status` zeigt die ID wie bisher, kein Fehler.
- **T4:** `status` mit Namen → Ausgabe enthält Name und ID (z. B.
  `A55 – Session-Namen (sabc): …`).
- **T7:** Unicode (`–`, `ä`, `ö`) überlebt `start`/`name`/`status` (JSON mit
  `ensure_ascii=False`).

**Umsetzung:**
- `REGISTRY_FELDER` um `name` erweitern (13 Felder); `_standard_eintrag` setzt
  `name: ""`.
- `cmd_start`: `--name` validieren (getrimmt nicht leer, sonst `EingabeFehler` →
  Exit 2) und setzen; ohne `--name` bleibt ein vorhandener Name erhalten.
- Neuer Befehl `name <session-id> "<Name>"` (`cmd_name` + Parser): nur für
  registrierte Sessions, leerer Name = EingabeFehler, Schreiben über
  `schreibe_registry` (atomar).
- `cmd_status`: bei vorhandenem Namen `{name} (s{id}): …`, sonst `s{id}: …`
  (bestehendes Format).
- Bestehenden Test `test_start_legt_registry_an` an 13 Felder anpassen.

**Abhängigkeiten:** keine.

## P2: API-Feld `name` (`sessions_api.py`)

**Ziel:** `/api/sessions` liefert `name` je Eintrag (`""` bei Altdaten), `id`
bleibt unverändert; auch das Ergebnis von `markiere` enthält den Namen.

**Dateien:** `definitions/app/sessions_api.py`,
`definitions/app/tests/test_sessions_api.py`

**Testfälle (zuerst, rot):**
- **T5a:** Registry-Eintrag mit `name` → API-Eintrag enthält `name`, `id`
  unverändert.
- **T5b:** Eintrag ohne `name` → `name == ""` (Fallback).
- **T5c:** kaputte Registry-Datei → Hinweis-Eintrag mit `name == ""`.
- **T5d:** `FELDER`-Set der API-Tests um `name` erweitern; `markiere`-Antwort
  enthält `name`.

**Umsetzung:** `_eintrag`, `_kaputter_eintrag` und `_ergebnis` um
`"name": str(eintrag.get("name") or "")` ergänzen.

**Abhängigkeiten:** P1 (Registry-Format; das Lesen reicht `name` durch).

## P3: Sessions-Tabelle (`sessions.js`, `style.css`)

**Ziel:** Erste Spalte zeigt den Namen als Haupttext und die ID als kleinen
Zusatz; ohne Namen weiterhin nur die ID; Markierung „zu löschen markiert"
bleibt sichtbar.

**Dateien:** `definitions/app/static/js/sessions.js`,
`definitions/app/static/style.css`, `definitions/app/tests/test_sessions_ui.py`

**Testfälle (zuerst, rot):**
- **T6a:** benannter Eintrag → erste Zelle beginnt mit dem Namen und enthält die
  ID als Zusatz (eigenes Element mit Klasse `session-id`).
- **T6b:** Eintrag ohne Namen → erste Zelle zeigt nur die ID (bestehende Tests
  bleiben grün).
- **T6c:** markierter benannter Eintrag → Marke „zu löschen markiert" bleibt in
  der ersten Zelle.
- **T7 (UI):** Name mit `–`, `ä`, `ö` und HTML-Payload wird als Text gerendert
  (kein `img`/`script`-Knoten).

**Umsetzung:** `erstelleSessionZelle` erweitern; CSS-Klasse `.session-id`
(klein, gedämpft). Spaltenreihenfolge und Aktionen unverändert.

**Abhängigkeiten:** P2 (API-Feld `name`).

## P4: Spiegel, Doku und Verifikation

**Ziel:** `tools/session.py` (installierter Spiegel) ist inhaltsgleich zur Quelle,
Doku beschreibt Feld und Befehle, `definitions/verify.sh` ist grün.

**Dateien:** `tools/session.py` (Spiegel), `README.md` bzw.
`definitions/README.md` (Session-Registry: `start --name`, `name`, Feld `name`),
ggf. `wissen/features/session-kommunikation.md` (Zugehörige Aufgaben).

**Tests:** `test_verteilung.py` (Spiegel-Drift) grün; Root-Suite
(`python3 -m pytest -q`) und `bash definitions/verify.sh .` grün.

**Abhängigkeiten:** P1–P3.

## P5: Bestandsdaten (AK-6)

**Ziel:** Vorhandene Sessions über `session.py name` sprechend benennen, soweit
eindeutig zuordenbar: Master (PM), A50, A54, A55. Nicht zuordenbare
Alt-Einträge (zwei PM-Sessions ohne Heartbeat) bleiben unbenannt und werden im
Abschlussbericht gemeldet.

**Dateien:** `wissen/sessions/*.json` (Laufzeitdaten, gitignored)

**Abhängigkeiten:** P1.

## Reihenfolge

P1 → P2 → P3 → P4 → P5 (jeweils Red → Green → Refactor; P2/P3 können nach P1
parallelisiert werden).
