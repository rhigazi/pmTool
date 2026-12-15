---
type: Task
title: "A51: Datei-Locks und harte Durchsetzung (Ausbaustufe)"
description: Feingranulare Sperren für gemeinsam genutzte Dateien und eine harte Barriere beim Commit, damit parallele Sessions auch heiße Dateien nicht gleichzeitig ändern.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: niedrig
assigned_to: coder
feature: /features/session-kommunikation.md
welle: wellen/w3.md
owner: ai
freigabe: true
aktuell: ""
---

# Ziel

Die Aufgaben-Sperren aus A47 verhindern Kollisionen auf Aufgaben-Ebene. Für **gemeinsam genutzte heiße Dateien** (z. B. `liste.js`, `detail.js`, `index.md`, `server.py`) kann das zu grob sein: Zwei verschiedene Aufgaben dürfen nicht gleichzeitig dieselbe Datei ändern. A51 ergänzt deshalb Datei-Sperren und eine harte Barriere beim Commit.

**Das ist die Ausbaustufe** – erst sinnvoll, wenn A45–A50 laufen und sich die groben Sperren bewährt haben.

# Akzeptanzkriterien

- **AK-1 (Datei-Sperre):** `session.py datei claim <pfad>` erzeugt eine Sperre unter `wissen/aufgaben/.sperren/dateien/` (Hash des normalisierten Pfads), mit Halter, Aufgabe, Lease. Konflikt → Exit 4 mit Halter und Aufgabe.
- **AK-2 (Kopplung):** Ein Aufgaben-Claim übernimmt die in `# Betroffene Dateien` genannten Pfade automatisch als Datei-Sperren (atomar, alles oder nichts); `release` gibt sie mit frei.
- **AK-3 (Commit-Barriere):** Ein `pre-commit`-Hook (oder ein äquivalentes `tools/pruefe_sperren.py` als Pflichtschritt) verweigert Commits, die Dateien ändern, welche von einer anderen Session gesperrt sind – mit klarer Meldung. Notfall-Ausnahme nur über den Menschen-Kanal (`--force` mit Vermerk).
- **AK-4 (Keine falschen Sperren):** Datei-Sperren toter Sessions werden vom Abgleich (A46) genauso freigegeben wie Aufgaben-Sperren.
- **AK-5 (Tests):** Zwei Claims auf dieselbe Datei, Kopplung Aufgabe→Dateien, Hook blockt/erlaubt, Aufräumen toter Datei-Sperren.
- **AK-6 (Abschluss):** Root-Suite grün, Spiegel erzeugt, Stand committed und gepusht.

# Testfälle (TDD)

Testdateien: `definitions/tools/tests/test_datei_locks.py` (neu).

- **T1:** Erster Datei-Claim → Exit 0; zweiter durch andere Session → Exit 4.
- **T2:** Aufgaben-Claim mit drei Dateien sperrt alle drei atomar; scheitert eine, wird keine gesperrt.
- **T3:** Release der Aufgabe gibt alle Datei-Sperren frei.
- **T4:** Tote Halterin → Abgleich gibt Datei-Sperren frei.
- **T5:** Commit-Hook blockt eine Änderung an fremd gesperrter Datei, erlaubt eigene/freie Dateien, `--force` nur mit Vermerk.

# Betroffene Dateien

`definitions/tools/session.py` (erweitern), `definitions/tools/session_abgleich.py` (Reaper, P3), `definitions/tools/pruefe_sperren.py` (neu), `definitions/tools/tests/test_datei_locks.py` (neu), `definitions/git-hooks/pre-commit` (neu) samt Einbindung, Spiegel `tools/session.py`, `tools/session_abgleich.py`, `tools/pruefe_sperren.py`, `tools/tests/test_datei_locks.py`, `.gitignore` (nur prüfen).

# Kontext

- Design-Konzept siehe [Entscheidungslog](/entscheidungen/log.md) 2026-12-12 und [Feature Session-Kommunikation](/features/session-kommunikation.md).
- Abhängigkeiten: [A47](/aufgaben/a47-aufgaben-claim.md), [A46](/aufgaben/a46-session-abgleich.md), [A50](/aufgaben/a50-sperr-durchsetzung.md).
- Harte Durchsetzung ist bewusst auf den Commit gelegt: Die Edit-Werkzeuge der Agenten lassen sich nicht zuverlässig wrappen; ein Hook ist versionierbar und prüfbar.

# Ergebnisse

- 2026-12-12 (PM): Aufgabe von der Projektleitung beauftragt („lege alle Aufgaben in Welle 3 an"), als A51 angelegt; Planung durch `planner` folgt. Freigabe steht aus (Menschen-Recht).
- 2026-12-13 (PM): Stand bestätigt: geplant und freigegeben (Welle 3), noch nicht in Arbeit. Die Umsetzung wartet auf den A50-Merge (A51-P4 hängt an A50-P1; A50 und A51 ändern dieselben heißen Dateien). Planabgleich und Dokumentation werden vorab erledigt.
- 2026-12-13 07:36 (PM): Session `ses_d92604f06ffeBlVhFnaOSO5uE3` seit 3 h untätig (Heartbeat 04:29), wartet auf A50-Merge. Auf Wunsch der Projektleitung in der Registry beendet; Fenster kann geschlossen werden. Wiederaufnahme nach dem Merge per neuem Startprompt.
- 2026-12-14 (coder, A51-Session): P1/P2 (Datei-Claim, Kopplung/Release) aus 976987c geprüft, P3 (Reaper für Datei-Sperren in `session_abgleich.py`) verifiziert. P4 umgesetzt: `definitions/tools/pruefe_sperren.py` (Commit-Barriere, Exit 4, `--force --vermerk`), `definitions/git-hooks/pre-commit` (ruft den Prüfer, `PMTOOL_SPERREN_FORCE` als Notfall-Kanal), Einbindung in `definitions/setup.sh` (Abschnitt 4a, fremder Hook bleibt unangetastet). Tests: `definitions/tools/tests/test_datei_locks.py` (T1–T5) und Verteilungstests in `test_verteilung.py`; Spiegel `tools/` erneuert. Noch offen: Push (Anweisung der Projektleitung: nicht pushen) und Doku in README (A50-P3-Text).
- 2026-12-15 (Projektleitung, Chat): **abgenommen.** A51 auf `abgeschlossen` gesetzt, Live-Status geleert; Umsetzung und Nachweise siehe oben (Lauf 4: 2590 passed, `verify.sh` Exit 0).
