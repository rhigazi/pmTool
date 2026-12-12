---
type: Task
title: "A49: App-Reiter Sessions mit Lösch-Markierung"
description: Eigener Reiter im PM-System, der alle laufenden Sessions mit Status und Sperren zeigt; die Projektleitung kann falsche Sessions als zu löschen markieren (Menschen-Kanal).
task_status: abgeschlossen
phase: 4 Umsetzung
aktuell: ""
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
- 2026-12-12 (PM): Freigabe liegt vor (Aufgabe + Welle W3). Start per `session.py claim a49-sessions-reiter` (erster echter Einsatz von A47), Umsetzung an `coder` vergeben.
- 2026-12-12 (coder): `sessions_api.py` (GET /api/sessions, POST /api/session/loeschen-markieren), `sessions.js` + Router, Server-Routen, Tests `test_sessions_api.py`/`test_sessions_ui.py`. AK-3 verlangte zusätzlich die Markierungs-Freigabe im A46-Abgleich (`session_abgleich.py`, beide Spiegel). 50 neue Tests, 1673 bestehende App-Tests grün.
- 2026-12-12 (reviewer): Erstes Review NACHBESSERUNG (W1: Schreibschranke `wissen/sessions/` durch doppelte Prozent-Kodierung umgehbar; H1–H4, H7). Nachbesserung durch `coder` (vollständige Dekodierung + `resolve_path`-Prüfung inkl. Symlink-Test, ID aus Dateistamm, Aktion nur bei aktiv/verwaist, robuste Klick-Handler, Neustart erbt keine Markierung) – **Gegenprüfung: BESTANDEN**; 58 App-Sessions-Tests + 59 Tools-Tests grün, Spiegel identisch. Offene Hinweise: H5 (Legacy-Sperrablage = A47-W2, in A50 verankert), H6 (Registry-Race), H8 (Kosmetik), H-A (Docstring `cmd_start`).
- 2026-12-12 (tester, Moli): Szenarien S1–S5 zweimal durchgespielt (vor und nach der Nachbesserung) – **alle bestanden**: Liste mit Status (aktiv/verwaist/unbekannt + Hinweis bei kaputter Datei, keine Aktion für kaputte Einträge), Markieren toter Sessions, Warnung + Bestätigung (inkl. „Markierung abgebrochen.") bei lebender Session, Markierung entfernen, Fehlerzustand (HTTP 500/Netzwerkfehler ohne unhandled Rejection). Gegen Testkopie auf Port 5055; echte Instanz/Registry unberührt.
- 2026-12-12 (PM): **Abschluss.** Claim released (Dauer 1 h 8 min, Ergebnis abgeschlossen), Commit `4aa4376`, AK-7 erfüllt (Root-Teilmenge grün: 58 Sessions-API/UI + 59 Tools + 1681 App-Tests).
