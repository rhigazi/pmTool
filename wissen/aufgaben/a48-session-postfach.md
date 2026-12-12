---
type: Task
title: "A48: Session-Postfach und Übergabe"
description: Nachrichten zwischen Sessions (Append-only-Postfach, gelesen bei Rundenwechsel) und ein strukturierter Übergabe-Abschnitt für die Arbeit an der nächsten Session.
task_status: abgeschlossen
phase: 4 Umsetzung
priority: mittel
assigned_to: coder
feature: /features/session-kommunikation.md
welle: wellen/w3.md
owner: ai
freigabe: true
---

# Ziel

Sessions sollen Arbeit an die nächste Session übergeben und sich gegenseitig informieren können, ohne dass jemand am Bildschirm wartet. A48 liefert dafür zwei Bausteine:

1. **Postfach:** append-only Nachrichten je Session (`wissen/sessions/<id>/inbox/…json`), gelesen bei jedem Rundenwechsel, quittiert nach dem Lesen.
2. **Übergabe:** ein validierter `# Übergabe`-Abschnitt in der Aufgaben-Datei (Stand, Nächster Schritt, Offene Fragen, Belege), den die nächste Session übernimmt.

Nachrichten sind JSON (keine `.md`), damit der OKF-Bundle-Scan sauber bleibt.

# Akzeptanzkriterien

- **AK-1 (Senden):** `session.py nachricht senden --an <id> --text "…"` legt atomar eine eindeutige Datei `<zeitstempel>-<von>.json` in `inbox/` des Empfängers an (Felder `von`, `an`, `zeit`, `text`, `betreff`). Es wird nie eine bestehende Nachricht überschrieben.
- **AK-2 (Lesen/Quittieren):** `postfach lesen` listet ungelesene Nachrichten chronologisch; `postfach quittieren <datei>` verschiebt sie nach `gelesen/` (idempotent). Ohne Quittung bleibt die Nachricht ungelesen.
- **AK-3 (Zustellbarkeit):** Existiert der Empfänger nicht (mehr), wird die Nachricht abgelehnt (Exit 2) oder als `unzustellbar` geloggt – nie still verschluckt.
- **AK-4 (Übergabe):** `uebergabe schreiben <aufgabe>` erzeugt bzw. aktualisiert einen `# Übergabe`-Abschnitt mit den Pflichtfeldern **Stand**, **Nächster Schritt**, **Offene Fragen**, **Belege**; fehlende Pflichtfelder → Exit 2, keine Änderung.
- **AK-5 (Sauberkeit):** Postfach-Dateien sind keine `.md`, gitignored und ändern `okf_bundle.scan()` nicht. Wird eine Session zum Löschen markiert/entfernt, wird ihr Postfach archiviert oder gelöscht (keine verwaisten Postfächer).
- **AK-6 (Abschluss):** Tests grün, Root-Suite grün, Spiegel erzeugt, Stand committed und gepusht.

# Testfälle (TDD)

Testdateien: `definitions/tools/tests/test_postfach.py` (neu).

- **T1:** Senden legt genau eine JSON-Datei beim Empfänger an; zwei Nachrichten in derselben Sekunde kollidieren nicht.
- **T2:** Lesen liefert chronologisch; Quittieren verschiebt nach `gelesen/`; zweites Quittieren ist harmlos.
- **T3:** Unbekannter Empfänger → Exit 2, nichts geschrieben bzw. Unzustellbar-Vermerk.
- **T4:** Übergabe mit allen Feldern → Abschnitt korrekt; fehlendes Feld → Exit 2, Datei unverändert.
- **T5:** Bestehender Übergabe-Abschnitt wird aktualisiert, nicht doppelt angelegt.
- **T6:** `okf_bundle.scan()` unverändert; Postfach-Dateien werden von Git ignoriert.
- **T7:** Entfernte Session → Postfach wird beim Aufräumen archiviert/entfernt.

# Betroffene Dateien

`definitions/tools/session.py` (erweitern), `definitions/tools/tests/test_postfach.py` (neu), Spiegel in `tools/`, `.gitignore`.

# Kontext

- Design-Konzept siehe [Entscheidungslog](/entscheidungen/log.md) 2026-12-12 und [Feature Session-Kommunikation](/features/session-kommunikation.md).
- Abhängigkeiten: [A45](/aufgaben/a45-session-registry.md) (Empfänger-IDs), [A46](/aufgaben/a46-session-abgleich.md) (Aufräumen). Die Pflicht „Postfach bei jedem Rundenwechsel prüfen" wird in [A50](/aufgaben/a50-sperr-durchsetzung.md) in `AGENTS.md` verankert.

# Ergebnisse

- 2026-12-12 (PM): Aufgabe von der Projektleitung beauftragt („lege alle Aufgaben in Welle 3 an"), als A48 angelegt; Planung durch `planner` folgt. Freigabe steht aus (Menschen-Recht).
- 2026-12-12 (PM): Umgesetzt in Worktree-Isolation `a48-session-postfach` (TDD): `test_postfach.py` (20 Tests für T1–T7 + Nachbesserungsfälle), `session.py` erweitert (`nachricht senden`, `postfach lesen/quittieren`, `uebergabe schreiben`, `raeume_postfach_auf`), `.gitignore`. Review: **freigegeben** nach einer Nachbesserungsrunde (W1 Quittier-Kollision, W2 Dateirechte, W4 Pfadgrenze auf `wissen/aufgaben/*.md`, S1 `--session`). **Belege:** fokussiert 45 grün, Root-Suite **1889 passed, 0 rot** (51:22 min), Spiegel `tools/` identisch. Code: Branch `a48-session-postfach` (`fb1e0bd`), gepusht; Merge nach `main` folgt, sobald der laufende A45/A46-Stand committed ist. Offen: `raeume_postfach_auf` beim Aufräumen einer Session einhängen (A46/A50).
