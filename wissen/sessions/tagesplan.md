---
type: Tagesplan
title: "Tagesplan"
stand: 2026-12-18
---
# Tagesplan des Masters
Verbindlicher Tagesablauf des Masters: Schritte in topologischer Reihenfolge,
Abhängigkeiten, Parallelität, Gates und Status an einer Stelle. Details
(Pakete, Testfälle, Akzeptanzkriterien) stehen ausschließlich in den
verlinkten Aufgaben-Dateien.
Neuester Tagesschnitt oben. Prüfen mit `python3 tools/tagesplan.py pruefen`,
nächster Schritt mit `python3 tools/tagesplan.py naechster`. Nur der Master
schreibt diese Datei.
## 2026-12-18
| # | Schritt | Aufgabe | Rolle/Session | Abhängig von | Parallel mit | Gate | Status | Notiz |
|---|---|---|---|---|---|---|---|---|
| 1 | A63 Planung (TDD-Pakete) | [A63](/aufgaben/a63-bulk-auswahl-alle-eintraege.md) | planner | — | — | Aufgabe-Freigabe | erledigt | `6e663fd` angenommen + `freigabe: true`, `d994d48` TDD-Plan P1–P5 und Status `geplant`; keine Blockade |
| 2 | A63 Umsetzung P1–Pn | [A63](/aufgaben/a63-bulk-auswahl-alle-eintraege.md) | coder | 1 | — | Aufgabe-Freigabe | erledigt | P1 `0c6c039`, P2 `2fae2d1`, P3 `e52ed16`, P4 `d17fd0f` — alle committet+pusht; A63 pausiert (Commit `954596b`), Rücknahme der A63-Commits läuft in A64 P1 |
| 3 | A63 Review | [A63](/aufgaben/a63-bulk-auswahl-alle-eintraege.md) | reviewer | 2 | — | Review | erledigt | Review ohne kritische/mittlere Befunde (A63-Stand); mit A63 pausiert, nicht weitergeführt |
| 4 | A63 Tester (Moli-Szenario) | [A63](/aufgaben/a63-bulk-auswahl-alle-eintraege.md) | tester | 2 | 5 | — | blockiert | durch A64 ersetzt (A63 pausiert, `954596b`) |
| 5 | A63 Doku, Gate und Push | [A63](/aufgaben/a63-bulk-auswahl-alle-eintraege.md) | documenter | 3 | 4 | Abnahme | blockiert | durch A64 ersetzt (A63 pausiert, `954596b`) |
| 6 | A64 Planung (TDD-Pakete) | [A64](/aufgaben/a64-uebersicht-nur-aufgaben.md) | planner | — | — | Aufgabe-Freigabe | erledigt | `491ccda` angenommen + `freigabe: true`, `954596b` TDD-Plan P1–P5 und Status `geplant`; keine Blockade |
| 7 | A64 Umsetzung P1–P3 | [A64](/aufgaben/a64-uebersicht-nur-aufgaben.md) | coder | 6 | — | Aufgabe-Freigabe | erledigt | P1 `19b2930` (A63-Rücknahme), P2 `4b2d75d` (`nurAufgaben` + 17 neue Tests), P3 `123c5d3` (UI-Tests angepasst), Verlauf `5f3a44e`; Fokuslauf 609 passed, Nachbartests 431 passed; gepusht |
| 8 | A64 Review | [A64](/aufgaben/a64-uebersicht-nur-aufgaben.md) | reviewer | 7 | 9 | Review | erledigt | FREIGEGEBEN: keine kritischen/mittleren Befunde; 609 Tests grün; A63-Rücknahme vollständig, Filter/Begleitblöcke/A62-Baseline korrekt; 3 niedrige Hinweise |
| 9 | A64 Tester (Moli-Szenario) | [A64](/aufgaben/a64-uebersicht-nur-aufgaben.md) | tester | 7 | 8 | — | erledigt | Moli-Szenario BESTANDEN (6/6 Schritte, 0 Produktfehler, 609 Tests grün, Leerfall geprüft); Test-Bundle /tmp/opencode/a64-tester, keine Schreibzugriffe in wissen/ |
| 10 | A64 Doku, Gate und Push | [A64](/aufgaben/a64-uebersicht-nur-aufgaben.md) | documenter | 8, 9 | — | Abnahme | erledigt | P5 Doku/OKF committet+gepusht (`db4617c`, `e0093e1`), Doku-/Nahtests 177 passed, `task_status: zur Abnahme`, A63 abgeschlossen (verworfen); Abnahme durch die Projektleitung erteilt (abgeschlossen, 2026-12-18) |
| 11 | A65 Planung (TDD) | [A65](/aufgaben/a65-tagesplan-bestandstest-tagesschnitt.md) | planner | — | — | Aufgabe-Freigabe | erledigt | Plan P1: `pruefe(..., tag="2026-12-14")` und `naechster --tag 2026-12-14` im historischen Test; `7d46473` Status geplant, Umsetzung beauftragt |
| 12 | A65 Umsetzung + verify | [A65](/aufgaben/a65-tagesplan-bestandstest-tagesschnitt.md) | coder | 11 | — | Aufgabe-Freigabe | erledigt | `297f4ed` (Quelle+Spiegel `test_tagesplan_bestand.py`): Bestand 4 passed, `test_t7` 1 passed, `verify.sh` Exit 0 |
| 13 | A65 Doku/Abschluss | [A65](/aufgaben/a65-tagesplan-bestandstest-tagesschnitt.md) | documenter | 12 | — | Abnahme | erledigt | Review FREIGEGEBEN; Verlauf/Log/Index aktualisiert, `task_status: zur Abnahme`, Commit+Push; Abnahme durch die Projektleitung erteilt (abgeschlossen, 2026-12-18) |
## 2026-12-14
| # | Schritt | Aufgabe | Rolle/Session | Abhängig von | Parallel mit | Gate | Status | Notiz |
|---|---|---|---|---|---|---|---|---|
| 1 | A58 P13-Nachlauf (Archiv in der App) | [A58](/aufgaben/a58-log-archivierung.md) | coder | — | 2, 5, 9 | — | erledigt | `63613ff`+`8e43f89`: Archiv schreibgeschützt, Lazy Loading, Sortierung; 200+304 Tests grün, Review frei |
| 2 | A60 P4 Tagesplan-Regel in AGENTS.md | [A60](/aufgaben/a60-tagesplan-master.md) | coder | — | 1 | — | erledigt | 8082731, 16 Strukturtests grün, Spiegel byte-gleich |
| 3 | A53-P3 Offen-Knopf in der Detailansicht | [A53](/aufgaben/a53-status-ruecksetzung-offen.md) | coder | extern: A50 abgenommen | — | Zentraler Lauf | erledigt | `c33177f`+Review `d26dde0`; `5558de2`: Doku-Drift + Pausiert-Semantik im Entscheidungslog; 387 fokussierte Tests grün |
| 4 | A56 P5–P8 Tagesstart | [A56](/aufgaben/a56-tagesstart.md) | coder | 1 | 7 | — | erledigt | `68090fc`: Suchweg-Zeile in Master- und Worker-Startprompts (T5b), Worker-Prompt Q2/Q4, Index/Feature/Log nachgezogen; 45+45+45+1+1 Tests grün, Spiegel byte-gleich |
| 5 | A51 P1–P4 Datei-Locks | [A51](/aufgaben/a51-datei-locks.md) | coder | — | 1, 9 | — | erledigt | `0f236b2`: Datei-Sperren, Reaper, pre-commit-Barriere, Doku + Spiegel; Graph 6381 Knoten (P5–P7 gibt es in der Planung nicht) |
| 6 | A60 P3 Tagesstart-Anbindung | [A60](/aufgaben/a60-tagesplan-master.md) | coder | 1, 4 | — | — | erledigt | `09b7fc7`: Tagesplan in der Tagesstart-Uebersicht + Master-Prompt; 53 + 48 fokussierte Tests gruen |
| 7 | A60 P5 App-Block Übersicht | [A60](/aufgaben/a60-tagesplan-master.md) | coder | 1 | 4 | — | erledigt | `e455439`: overview.tagesplan_block + additives Feld `tagesplan`, lesender Block in der Liste; 24+196+123+237 Tests grün |
| 8 | A60 P6/P7 Doku + Abschluss | [A60](/aufgaben/a60-tagesplan-master.md) | coder | 6, 7 | — | Abnahme | erledigt | P6 `88ce4a4` + Testfix `9a31f09`; P7 (Gesamtlauf, verify, Tester-Szenarien) im zentralen Lauf Schritt 9 |
| 9 | Zentraler Lauf + main-Push | — | PM | 1, 3, 5 | 1, 5 | Zentraler Lauf | erledigt | WIP-Nacharbeit `f4b4183`, Doku `b57b9f2`; Lauf 4 auf `f4b4183`: **2590 passed**, `verify.sh` Exit 0; main-Push `c5b4fcc` (Agent 1) |
| 10 | A39 gemeinsame Testrunde + README | [A39](/aufgaben/a39-testrunde-readme-abschluss.md) | PM | 9 | — | Abnahme | erledigt | Projektleitung schließt A39 ohne gemeinsame Runde ab; Test im nächsten Projekt, Wiederöffnung bei Befunden über „Offen" (A53); README Stand 2026-12-15 |
