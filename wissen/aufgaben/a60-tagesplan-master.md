---
type: Task
title: "A60: Tagesplan des Masters – Aufgaben, Abhängigkeiten, Reihenfolge und Parallelität an einer Stelle"
description: "Der Master führt je Tag einen verbindlichen Tagesplan: alle offenen Schritte in topologischer Reihenfolge, mit Abhängigkeiten, Parallelisierbarkeit, Gates, Owner-Session und Status – prüfbar per CLI, sichtbar im Tagesstart und in der App. Eine Quelle statt Master-Log-Prosa, Aufgaben-Index und Kopfrechnen."
task_status: in Planung
phase: 2 Planung
priority: hoch
assigned_to: planner
feature: /features/session-kommunikation.md
owner: ai
aktuell: "planner: Feinplan P1–P7 mit Testfällen und AK-Zuordnung wird erstellt"
freigabe: true
---
# Ziel
Der Master hält an **einer** Stelle fest, **was in welcher Reihenfolge** läuft, **was wovon abhängt**, **was parallel laufen darf** und **welches Gate** als Nächstes schließt. Der Tagesplan ist das operative Steuerinstrument des Masters (Tag), die Aufgaben-Dateien bleiben die fachliche Quelle (Details, Pakete, Testfälle), Wellen bleiben das Freigabe-Bündel.

# Problem heute
Die Reihenfolge steht verteilt in vier Quellen und wird im Kopf zusammengeführt:
- `wissen/sessions/master-log.md` – „Nächste Schritte" als Prosa, ohne Status je Schritt
- `wissen/aufgaben/index.md` – Aufgabenstatus, aber keine Tagesreihenfolge
- `wissen/wellen/w3.md` – Zugehörigkeit, keine Sequenz
- Aufgaben-Dateien – Paketfolge je Aufgabe (z. B. A58 P1→P13), ohne Bezug zu anderen Aufgaben

Folgen, die heute real aufgetreten sind: ein blockierter Schritt (A53-P3 wartet auf A50 in `main`) war nur über zwei Dateien erkennbar; „parallel möglich" wurde ad hoc entschieden; Gate-Zustände (Aufgabe frei? Welle frei? Lauf grün?) mussten einzeln geprüft werden; der nächste Schritt war nicht ableitbar, sondern Verhandlung.

# Abgrenzung (Nicht-Ziele)
- **Kein Ersatz** für die Aufgaben-Datei: Pakete, Testfälle, Akzeptanzkriterien stehen ausschließlich dort; der Plan verlinkt nur.
- **Kein Ersatz** für das Master-Log: das Log ist Historie, der Plan ist Vorhersage/Steuerung des Tages.
- **Keine** Zeitschätzung, kein Gantt, keine Termine, keine Kapazitätsplanung.
- **Kein** neuer Schreib-Endpunkt und kein neuer App-Reiter (die App zeigt den Plan nur lesend an).

# Akzeptanzkriterien
- **AK-1 (Eine Quelle):** `wissen/sessions/tagesplan.md` mit OKF-Frontmatter (`type: Tagesplan`), Tagesschnitte `## YYYY-MM-DD`, neuester oben. Rolling-Datei, Historie im Git; ältere Tagesschnitte werden später über die A58-Rotationsmechanik archiviert.
- **AK-2 (Struktur je Schritt):** `#`, `Schritt`, `Aufgabe` (Link), `Rolle/Session`, `Abhängig von`, `Parallel mit`, `Gate`, `Status`, `Notiz`. Status ∈ `offen | läuft | wartet | erledigt | blockiert`.
- **AK-3 (Topologische Reihenfolge):** Jede Abhängigkeit zeigt auf einen **früheren** Schritt derselben Tagessektion oder auf `extern: <Grund>`. Keine Zyklen, keine Selbstbezüge, Nummern fortlaufend.
- **AK-4 (Parallelität explizit):** Schritte ohne Abhängigkeit zueinander dürfen gleichzeitig `läuft` sein; `Parallel mit` benennt den Partner. Der Plan weist „läuft parallel: Nr. …" aus. Parallele Schritte **derselben** Aufgabe nur bei dateidisjunkten Paketen und mit ausdrücklichem `Parallel mit` (sonst Warnung).
- **AK-5 (Nächster Schritt ableitbar):** `tagesplan.py naechster` liefert genau den ersten `offen`-Schritt, dessen Abhängigkeiten `erledigt` sind; für `blockiert` wird der Blocker ausgegeben.
- **AK-6 (Gates sichtbar und geprüft):** Gate-Werte `Aufgabe-Freigabe`, `Wellen-Freigabe`, `Zentraler Lauf`, `Review`, `Abnahme`, `Push`, `—`. Der Validator liest `freigabe` aus der Aufgaben-/Wellen-Datei und meldet `läuft` ohne Freigabe als **Fehler** (fail-closed), nicht als Warnung.
- **AK-7 (Validator):** `python3 tools/tagesplan.py pruefen [--tag YYYY-MM-DD]` prüft Datei/Frontmatter, Nummernkreis, Aufgaben-Links, Abhängigkeiten, Zyklen, Pflichtfelder und Gate-Konsistenz; Exit 0/1 mit klaren Meldungen. `--json` liefert ein stabiles Schema für die App.
- **AK-8 (Tagesstart):** `tagesstart.py --uebersicht` zeigt Kopf (Datum, Anzahl Schritte, nächster Schritt, parallel laufend, blockiert inkl. Grund) und **warnt**, wenn der Plan fehlt oder `Stand` älter als heute ist; `--prompts` nimmt den Plan in den Master-Startprompt auf.
- **AK-9 (Pflegepflicht):** Der Master aktualisiert den Plan im **selben Zug** wie Annahme, Beauftragung, Phasenwechsel, Abschluss, Blockade und Tagesstart. Regel in `definitions/AGENTS.md` (SOT) + Spiegel `AGENTS.md`: „Nur der Master schreibt den Tagesplan; Worker führen weiterhin nur `aktuell` in ihrer Aufgabe."
- **AK-10 (Kein Duplikat):** Der Plan enthält keine Kopien von Paketplänen/Testfällen, nur Schrittbezeichnung + Link. Detailtiefe: Aufgabe plus Paket (z. B. „A58 P13 Abschluss").
- **AK-11 (App):** Die Übersicht zeigt einen kompakten, lesenden Block „Tagesplan" (nächster Schritt, parallel laufend, blockiert, Link auf die Datei). Kein neuer Reiter, kein neuer Endpunkt.
- **AK-12 (Initialplan & Abnahme):** Der Initialplan ordnet die heute offenen Aufgaben (A39, A51, A53, A56, A58, A59) korrekt ein, inklusive der echten Blocker (A50-Merge → A53-P3; A58 → A60-P3; A59 → A60-P4). Feature-/Log-Doku, Tests, Spiegel und zentraler Lauf grün.

# Planmodell (Vorgabe an den `planner`)
Beispiel für einen Tagesschnitt (verkürzt):

| # | Schritt | Aufgabe | Rolle/Session | Abhängig von | Parallel mit | Gate | Status | Notiz |
|---|---|---|---|---|---|---|---|---|
| 1 | A58 P12/P13 Abschluss | [A58](/aufgaben/a58-log-archivierung.md) | coder | — | 2 | Review | läuft | Push gesperrt bis Lauf |
| 2 | A59 P1 Regel-Tests | [A59](/aufgaben/a59-agents-md-refactoring.md) | coder | — | 1 | — | läuft | AGENTS unangetastet |
| 3 | Zentraler Lauf + Push | — | PM | 1 | — | Zentraler Lauf | blockiert | auf 1 und Freigabe |
| 4 | A53-P3 | [A53](/aufgaben/a53-status-ruecksetzung-offen.md) | coder | 3 | — | Aufgabe-Freigabe | blockiert | braucht A50 in main |
| 5 | A60 P1/P2 | [A60](/aufgaben/a60-tagesplan-master.md) | coder | — | — | Aufgabe-Freigabe | offen | eigene Dateien, startbar |

Verbindliche Auslegung:
- **„Erledigt" heißt belegt:** Status `erledigt` nur mit Commit/Befund in der Notiz.
- **`läuft` heißt genau eine Session:** Rolle + Session-ID sind Pflicht; zwei `läuft` auf derselben Aufgabe nur mit `Parallel mit`.
- **Externe Blocker** werden als `extern: <Grund>` geführt (z. B. `extern: A50-Merge in main`) und zählen als offen.
- **Gate-Konflikt = Fehler:** Aufgabe ohne `freigabe: true` (oder Welle ohne Freigabe) darf nicht `läuft` sein.
- **Plan ist verbindlich:** Abweichung nur durch Master-Update im selben Zug, nie stillschweigend.

# Grober Paketvorschlag (der `planner` verfeinert)
- **P1 – Format + Initialplan:** Datei `wissen/sessions/tagesplan.md`, Tagesschnitt für heute, offene Aufgaben korrekt geordnet; nur Daten/Doku.
- **P2 – Werkzeug:** `definitions/tools/tagesplan.py` (Parser, Validator, Renderer, `naechster`, `--json`) + `test_tagesplan.py`.
- **P3 – Tagesstart:** Übersicht/Prompts/Stand-Warnung; **erst nach A58-P13** (gemeinsame Datei `tagesstart.py`).
- **P4 – Regeln:** Abschnitt in `definitions/AGENTS.md` + Spiegel; **erst nach A59-P6/P7** (Single-Writer auf `AGENTS.md`).
- **P5 – App:** lesender Block in der Übersicht + Tests.
- **P6 – Doku/Spiegel:** Feature, README-Werkzeugliste, Projekt-Log, `setup.sh`/`verify.sh`-Abgleich.
- **P7 – Abschluss:** zentraler Lauf, Abnahme durch die Projektleitung.

# Betroffene Dateien
`wissen/sessions/tagesplan.md` (neu) · `definitions/tools/tagesplan.py` (neu) · `tools/tagesplan.py` (Spiegel) · `definitions/tools/tests/test_tagesplan.py` (neu) · `definitions/tools/tagesstart.py` + `tools/tagesstart.py` + `test_tagesstart.py` · `definitions/app/overview.py`, `definitions/app/static/js/*`, `definitions/app/tests/test_overview.py` (P5) · `definitions/AGENTS.md` + `AGENTS.md` (P4) · `wissen/features/session-kommunikation.md`, `wissen/log.md`, `wissen/aufgaben/index.md`, `README`-Werkzeugliste.

# Abhängigkeiten & Konflikte
- **A58 hält `tagesstart.py` bis P13** → A60-P3 startet erst nach dem A58-Abschluss/Merge.
- **A59 hält `AGENTS.md` und `definitions/AGENTS.md` (P6/P7)** → A60-P4 erst danach; keine parallelen AGENTS-Edits.
- **A56** hat die Tagesstart-Prozedur begründet; A60 baut darauf auf und erweitert nur.
- **A51 (Datei-Locks)** betrifft ebenfalls `tools/`; keine gemeinsame Datei, aber `setup.sh`/`verify.sh`-Nähe prüfen.
- **A60-P1/P2 sind eigenständig** (neue Dateien) und können nach Freigabe sofort laufen, auch solange A58/A59 noch laufen.

# Testfälle (Grob; `planner` schärft)
- **T1** gültiger Plan → Exit 0, `naechster` korrekt.
- **T2** doppelte/springende Nummer → Fehler; **T3** unbekannte Aufgabe/Datei → Fehler.
- **T4** Zyklus und **T5** Selbstbezug → Fehler mit Pfadangabe.
- **T6** `erledigt` bei offener Abhängigkeit → Fehler.
- **T7** `läuft` ohne Rolle/Session → Fehler.
- **T8** `läuft` ohne `freigabe: true` (Aufgabe bzw. Welle) → Fehler (fail-closed).
- **T9** `extern:`-Blocker zählt als offen, `naechster` überspringt den Schritt.
- **T10** parallel laufende Schritte werden ausgewiesen; gleiche Aufgabe ohne `Parallel mit` → Warnung.
- **T11** `--json`-Schema stabil; **T12** Tagesstart-Übersicht inkl. fehlendem/veraltetem Plan.
- **T13** Spiegel-Drift `definitions/tools/tagesplan.py` vs. `tools/tagesplan.py` → Fehler.

# Fragen an die Projektleitung
**Q1 – Datei- und Archivform:** Eine rolling Datei `wissen/sessions/tagesplan.md` mit Tagesschnitten (neuester oben) oder eine Datei pro Tag (`wissen/sessions/tagesplan/YYYY-MM-DD.md`)?
- *Default:* rolling Datei mit Tagesschnitten; ältere Schnitte wandern später über die A58-Rotation ins Archiv, Historie bleibt im Git. Bis zur Antwort plane ich mit dem Default.

**Q2 – App-Anzeige:** Kompakter Block in der Übersicht (Default) oder in dieser Aufgabe nur Datei + CLI?
- *Default:* Block in der Übersicht, lesend, kein neuer Reiter/Endpunkt. Bis zur Antwort bleibt P5 im Scope, aber als letztes Paket.

**Q3 – Detailtiefe:** Schritte auf Aufgaben-Ebene oder Aufgabe + Paket (z. B. „A58 P13")?
- *Default:* Aufgabe + Paket, weil daran die echten Abhängigkeiten hängen.

**Q4 – Pflege:** Nur der Master schreibt den Plan; Worker führen weiterhin nur `aktuell` in ihrer Aufgabe. Einverstanden?
- *Default:* ja. Bis zur Antwort gilt: Worker editieren den Plan nie.

**Q5 – Aufbewahrung:** Tagesschnitte dauerhaft im rolling File (nur Git-Historie) oder nach A58-Mechanik ins Archiv?
- *Default:* nach A58-Mechanik archivieren, damit der Plan selbst nicht zum Wachstumsproblem wird.

**Q6 – Umfang der Ziele:** Soll der Plan auch Wellen-/Meilensteinziele tragen, oder ausschließlich den Tagesablauf?
- *Default:* ausschließlich Tagesablauf; Welle/Meilenstein bleiben in `wissen/wellen/`.

# Ergebnisse
- 2026-12-14 (PM): Aufgabe von der Projektleitung im Chat beauftragt („wir sollten immer einen Tagesplan haben, in dem alle Abhängigkeiten, Aufgaben, Reihenfolge und Parallelität festgehalten werden — das ist eine Aufgabe, die der Master managen muss"). Als **A60** angenommen: Kennung im Titel, Datei `a60-tagesplan-master.md`, Index-Eintrag, `task_status: offen`, `phase: 2 Planung`, **keine Freigabe** (fail-closed). Nächster Schritt: `planner`-Feinplanung nach Q1–Q6; Umsetzung erst nach `freigabe: true`.

# Entscheidungen des Masters (2026-12-14)

Kontext: Die Projektleitung hat die Aufgabe im Chat beauftragt; sie hat für A59 bereits entschieden, dass ich Vorschläge eigenständig entscheide. Die Defaults trage ich als Entscheidung ein.

> **Antwort (Master, 2026-12-14) – Q1 (Datei- und Archivform):** Rolling Datei `wissen/sessions/tagesplan.md` mit Tagesschnitten, neuester oben. Kein Verzeichnis pro Tag.

> **Antwort (Master, 2026-12-14) – Q2 (App-Anzeige):** Lesender Block in der Übersicht, kein neuer Reiter, kein neuer Endpunkt; als **letztes** Paket (nach CLI und Tagesstart-Anbindung), weil `overview.py` hot ist.

> **Antwort (Master, 2026-12-14) – Q3 (Detailtiefe):** Aufgabe + Paket (z. B. „A58 P13"), weil die echten Abhängigkeiten dort hängen.

> **Antwort (Master, 2026-12-14) – Q4 (Pflege):** Nur der Master schreibt den Plan; Worker führen weiterhin nur `aktuell` in ihrer Aufgabe. Worker editieren den Plan nie.

> **Antwort (Master, 2026-12-14) – Q5 (Aufbewahrung):** Nach A58-Mechanik archivieren (Stichtag, ein Archiv je Monat), damit der Plan nicht selbst zum Wachstumsproblem wird. Hängt an A58 P12.

> **Antwort (Master, 2026-12-14) – Q6 (Umfang):** Ausschließlich Tagesablauf; Wellen und Meilensteine bleiben in `wissen/wellen/`.

- 2026-12-14 (Master): Kontrolle der angelegten Aufgabe — Form ok (Kennung im Titel, Dateiname, `owner: ai`, **kein `freigabe`** = fail-closed), Index-Eintrag vorhanden. Q1–Q6 entschieden (Defaults übernommen), `task_status: in Planung`. Nächster Schritt: `planner`-Feinplanung nach TDD; Umsetzung erst nach `freigabe: true`.
- 2026-12-14 (Freigabe der Projektleitung, Chat): **„A60 ist freigegeben"** — bestätigt. Gate ist offen (`freigabe: true`). **Auslegung:** Umsetzung der geplanten Pakete (Tagesplan-Datei, CLI, Tagesstart-Anbindung, App-Block zuletzt) ist frei; die Planung selbst ist der Prüf-Stopp — der Master kontrolliert die Feinplanung, bevor der coder die Pakete abarbeitet. Kein Push durch die Session, keine echte Log-Archivierung (A58 P12 bleibt separat), Root-Suite/`verify.sh` laufen zentral durch den Master.
