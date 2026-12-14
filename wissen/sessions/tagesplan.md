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
| 1 | A58 P12/P13 Abschluss | [A58](/aufgaben/a58-log-archivierung.md) | coder | — | 2 | Push | wartet | Push wartet auf den zentralen Lauf |
| 2 | A59 P1 Regel-Tests | [A59](/aufgaben/a59-agents-md-refactoring.md) | coder | — | 1 | — | läuft | AGENTS unangetastet |
| 3 | Zentraler Lauf + Push | — | PM | 1, 2 | — | Zentraler Lauf | blockiert | wartet auf 1 und 2 |
| 4 | A60 P1/P2 | [A60](/aufgaben/a60-tagesplan-master.md) | coder | — | — | Aufgabe-Freigabe | läuft | eigene Dateien, dateidisjunkt zu 1 und 2 |
| 5 | A53-P3 | [A53](/aufgaben/a53-status-ruecksetzung-offen.md) | coder | extern: A50-Merge in main | — | Aufgabe-Freigabe | blockiert | braucht A50 in main |
| 6 | A60 P3 | [A60](/aufgaben/a60-tagesplan-master.md) | coder | extern: A58-P13 | — | Aufgabe-Freigabe | blockiert | hält tagesstart.py |
| 7 | A60 P4 | [A60](/aufgaben/a60-tagesplan-master.md) | coder | extern: A59-P6/P7 | — | Aufgabe-Freigabe | blockiert | hält AGENTS.md |
| 8 | A60 P5 | [A60](/aufgaben/a60-tagesplan-master.md) | coder | extern: A58-Abschluss | — | Aufgabe-Freigabe | blockiert | hält overview.py |
