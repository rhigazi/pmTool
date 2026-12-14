---
type: Tagesplan
title: "Tagesplan"
stand: 2026-12-14
---
# Tagesplan des Masters

Verbindlicher Tagesablauf des Masters: Schritte in topologischer Reihenfolge,
Abhängigkeiten, Parallelität, Gates und Status an einer Stelle. Details
(Pakete, Testfälle, Akzeptanzkriterien) stehen ausschließlich in den
verlinkten Aufgaben-Dateien.

Neuester Tagesschnitt oben. Prüfen mit `python3 tools/tagesplan.py pruefen`,
nächster Schritt mit `python3 tools/tagesplan.py naechster`. Nur der Master
schreibt diese Datei.

## 2026-12-14

| # | Schritt | Aufgabe | Rolle/Session | Abhängig von | Parallel mit | Gate | Status | Notiz |
|---|---|---|---|---|---|---|---|---|
| 1 | A58 P13-Nachlauf (Archiv in der App) | [A58](/aufgaben/a58-log-archivierung.md) | coder | — | 2, 3, 4 | — | läuft | P12 ausgeführt; Nachlauf: archiv/ in overview, Lazy-Loading, Sortierung |
| 2 | A60 P4 Tagesplan-Regel in AGENTS.md | [A60](/aufgaben/a60-tagesplan-master.md) | coder | — | 1, 4 | — | erledigt | 8082731, 16 Strukturtests grün, Spiegel byte-gleich |
| 3 | A53-P3 Offen-Knopf in der Detailansicht | [A53](/aufgaben/a53-status-ruecksetzung-offen.md) | coder | extern: A50 abgenommen | 1, 4 | Zentraler Lauf | wartet | umgesetzt c33177f + Review frei d26dde0, 110 Tests grün; zentraler Lauf offen |
| 4 | A56 P3–P8 Tagesstart | [A56](/aufgaben/a56-tagesstart.md) | coder | — | 1, 2, 3 | — | läuft | eigene Session arbeitet |
| 5 | A39 gemeinsame Testrunde + README | [A39](/aufgaben/a39-testrunde-readme-abschluss.md) | PM | 1, 2, 3, 4 | — | Abnahme | offen | Runde mit der Projektleitung, S1–S16 |
| 6 | Zentraler Lauf + main-Push | — | PM | 1, 2, 3, 4 | — | Zentraler Lauf | blockiert | pytest + verify.sh einmal, Merge freigegeben |
| 7 | A51 Datei-Locks | [A51](/aufgaben/a51-datei-locks.md) | coder | 6 | — | Zentraler Lauf | blockiert | erst nach A50 in main |
| 8 | A60 P3 Tagesstart-Anbindung | [A60](/aufgaben/a60-tagesplan-master.md) | coder | 1 | — | Aufgabe-Freigabe | blockiert | hält tagesstart.py, wartet auf A58-P13 |
| 9 | A60 P5 App-Block Übersicht | [A60](/aufgaben/a60-tagesplan-master.md) | coder | 1, 6 | — | Aufgabe-Freigabe | blockiert | hält overview.py, wartet auf A58-Abschluss |
| 10 | A60 P6/P7 Doku + Abschluss | [A60](/aufgaben/a60-tagesplan-master.md) | coder | 8, 9 | — | Abnahme | blockiert | danach Abnahme durch die Projektleitung |
