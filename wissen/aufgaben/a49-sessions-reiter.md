---
type: Task
title: "A49: App-Reiter Sessions mit Lösch-Markierung"
description: Eigener Reiter im PM-System, der alle laufenden Sessions mit Status und Sperren zeigt; die Projektleitung kann falsche Sessions als zu löschen markieren (Menschen-Kanal).
task_status: in Umsetzung
phase: 4 Umsetzung
aktuell: "coder: Umsetzung A49 (Sessions-Reiter, API + UI)"
priority: mittel
assigned_to: coder
feature: /features/session-kommunikation.md
welle: wellen/w3.md
owner: ai
freigabe: true
---

# Ziel

Die Projektleitung muss sehen, welche Sessions aktuell laufen, und falsche bzw. verwaiste Einträge selbst als zu löschen markieren können – sonst halten Geister-Sessions das System gesperrt. A49 ergänzt dafür die Lese-API `GET /api/sessions`, den Menschen-Kanal `POST /api/session/loeschen-markieren` und einen eigenen Navigationspunkt „Sessions" in der App.

# Akzeptanzkriterien

- **AK-1 (Lese-API):** `GET /api/sessions` liefert je Arbeitssession: `id`, `rolle`, `verzeichnis`, `heartbeat`, `heartbeat_alter`, `status` (aktiv/verwaist/beendet), `unter_agenten`, `gehaltene_sperren`, `markiert_loeschen`. Fehlerhafte Registry-Dateien erzeugen keinen 500er, sondern einen Eintrag mit Hinweis.
- **AK-2 (Menschen-Kanal):** `POST /api/session/loeschen-markieren` setzt `markiert_loeschen: true` (+ Zeit, Herkunft `mensch`) und ist reversibel (`entfernen: true`). Es gibt **keinen** KI-Endpunkt dafür – analog zur Freigabe bleibt das ein Menschen-Recht.
- **AK-3 (Bestätigung bei lebender Session):** Ist die markierte Session laut [A46](/aufgaben/a46-session-abgleich.md) noch lebendig, antwortet die API mit `lebt: true` und ändert nichts; erst `bestaetigen: true` markiert sie. Der nächste Abgleich gibt markierte Sessions frei und entfernt sie.
- **AK-4 (UI):** Neuer Navigationspunkt „Sessions" über den bestehenden Hash-Router; Tabelle `Session | Rolle | Verzeichnis | Heartbeat | Status | Sperren | Aktion`; Leer- und Fehlerzustand; Bestätigungsdialog; sichtbare Markierung. Der bestehende A10-Vertrag bleibt: keine `index.html`-Änderung nötig (Navigation und Tabelle per JS, z. B. `sessions.js`).
- **AK-5 (Szenarien):** Moli-Szenarien S1 Liste mit zwei Sessions, S2 Markieren einer toten Session, S3 Warnung + Bestätigung bei lebender Session, S4 Markierung entfernen, S5 Fehlerzustand (API kaputt) – alle bestanden.
- **AK-6 (Tests):** API-Tests (inkl. Menschen-Kanal, Bestätigungslogik, kaputte Datei), DOM-Harness-Tests, keine neuen Abhängigkeiten.
- **AK-7 (Abschluss):** Root-Suite grün, Stand committed und gepusht.

# Testfälle (TDD)

Testdateien: `definitions/app/tests/test_sessions_api.py` (neu), `definitions/app/tests/test_sessions_ui.py` (neu).

- **T1:** `GET /api/sessions` mit zwei Einträgen → sortierte Liste, Heartbeat-Alter plausibel.
- **T2:** Kaputte JSON-Datei → Eintrag mit Hinweis, HTTP 200.
- **T3:** Markieren einer toten Session → `markiert_loeschen: true`, Datei geschrieben, Log-Zeile.
- **T4:** Markieren einer lebenden Session ohne Bestätigung → `lebt: true`, unverändert.
- **T5:** Gleiches mit `bestaetigen: true` → markiert.
- **T6:** `entfernen: true` → Markierung weg.
- **T7:** KI-Weg (Meta-Endpunkt o. ä.) für die Markierung → 403.
- **T8 (DOM):** Tabelle rendert alle Spalten, Aktion nur bei nicht beendeten Sessions, Bestätigungsdialog wird gezeigt; XSS-sicheres Rendering.
- **T9 (Router):** Neuer Punkt ist erreichbar und markiert die aktive Navigation, ohne `index.html` zu ändern.

# Betroffene Dateien

`definitions/app/server.py`, `definitions/app/sessions_api.py` (neu, falls getrennt), `definitions/app/static/js/sessions.js` (neu), `definitions/app/static/js/app.js` (Router/Navigation), ggf. `definitions/app/static/style.css`, `definitions/app/tests/test_sessions_api.py` (neu), `definitions/app/tests/test_sessions_ui.py` (neu), Spiegel/Distribution `app/` bzw. `definitions/app/`.

# Kontext

- Entscheidungen der Projektleitung (2026-12-12): Sessions müssen im PM-System in einem eigenen Reiter sichtbar sein; Lösch-Markierung ist ausdrücklich gewünscht, damit falsche Einträge nicht das System gesperrt halten.
- Design-Konzept siehe [Entscheidungslog](/entscheidungen/log.md) 2026-12-12 und [Feature Session-Kommunikation](/features/session-kommunikation.md).
- Abhängigkeiten: [A45](/aufgaben/a45-session-registry.md) (Registry), [A46](/aufgaben/a46-session-abgleich.md) (Lebendigkeit), [A47](/aufgaben/a47-aufgaben-claim.md) (Sperren).

# Ergebnisse

- 2026-12-12 (PM): Aufgabe von der Projektleitung beauftragt („lege alle Aufgaben in Welle 3 an"), als A49 angelegt; Planung durch `planner` folgt. Freigabe steht aus (Menschen-Recht).
