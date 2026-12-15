---
type: Task
title: "A60: Tagesplan des Masters – Aufgaben, Abhängigkeiten, Reihenfolge und Parallelität an einer Stelle"
description: "Der Master führt je Tag einen verbindlichen Tagesplan: alle offenen Schritte in topologischer Reihenfolge, mit Abhängigkeiten, Parallelisierbarkeit, Gates, Owner-Session und Status – prüfbar per CLI, sichtbar im Tagesstart und in der App. Eine Quelle statt Master-Log-Prosa, Aufgaben-Index und Kopfrechnen."
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: hoch
assigned_to: coder
feature: /features/session-kommunikation.md
owner: ai
aktuell: ""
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

# Planung (planner)

## Verbindliche Auslegung des Feinplans

**Plan-Datei (Q1-Default):** `wissen/sessions/tagesplan.md`, rolling, Tagesschnitte `## YYYY-MM-DD`, neuester oben.

Frontmatter (Pflicht): `type: Tagesplan`, `title: "Tagesplan"`, `stand: YYYY-MM-DD` (Datum der letzten Master-Pflege). Kein weiteres Pflichtfeld; unbekannte Felder sind erlaubt.

Tagesschnitt-Tabelle mit genau neun Spalten in dieser Reihenfolge:
`#` · `Schritt` · `Aufgabe` · `Rolle/Session` · `Abhängig von` · `Parallel mit` · `Gate` · `Status` · `Notiz`

Auslegung der Zellen (Parser-Regeln):
- `#`: ganze Zahl ≥ 1, je Tagesschnitt lückenlos aufsteigend ab 1.
- `Schritt`: freier Text, Detailtiefe „Aufgabe + Paket" (Q3-Default, z. B. `A58 P13 Abschluss`).
- `Aufgabe`: Markdown-Link `[A58](/aufgaben/a58-log-archivierung.md)` **oder** `—`. Ziel muss unter `wissen/aufgaben/` existieren.
- `Rolle/Session`: `<Rolle>` oder `<Rolle> <ses_…>`; Rollen `planner|coder|reviewer|tester|documenter|PM` (case-insensitiv). Pflicht bei Status `läuft`.
- `Abhängig von`: `—`, oder kommagetrennte Nummern (`1, 3`), oder `extern: <Grund>`. Nur Nummern **kleiner** der eigenen; `extern:` zählt als offen.
- `Parallel mit`: `—` oder kommagetrennte Nummern (beidseitig, sonst Warnung).
- `Gate`: genau einer aus `Aufgabe-Freigabe`, `Wellen-Freigabe`, `Zentraler Lauf`, `Review`, `Abnahme`, `Push`, `—`.
- `Status`: genau einer aus `offen`, `läuft`, `wartet`, `erledigt`, `blockiert`.
- `Notiz`: freier Text, `—` erlaubt; Belegpflicht bei `erledigt` (Commit/Befund) nur als Warnung, nicht als Fehler.

## CLI-Schnittstellen (stabil, nur Standardbibliothek)

```
python3 tools/tagesplan.py pruefen   [--tag YYYY-MM-DD] [--json] [--bundle PFAD]
python3 tools/tagesplan.py naechster [--tag YYYY-MM-DD] [--json] [--bundle PFAD]
```

- `--bundle` Default: `wissen/` im CWD oder darüber (gleiche Auflösung wie `tagesstart.py`).
- `--tag` Default: neuester Tagesschnitt der Datei; ein nicht vorhandener Tag ist ein **Aufruffehler** (Exit 2), kein Befund.
- Textausgabe `pruefen`: eine Zeile je Befund, Format `Schritt <nr|-> <feld>: <meldung>`; Warnungen mit Präfix `Warnung:`. Abschlusszeile `OK: <n> Schritte, keine Befunde` bzw. `Fehler: <n> Befunde`.
- Textausgabe `naechster`: stdout genau `Nr <n> – <Schritt>`; ist der Schritt blockiert, zusätzlich auf stderr `blockiert durch: <gründe>` (stdout bleibt einzeilig, damit Aufrufer unverändert parsen können); ohne Kandidaten `kein offener Schritt`.
- `--json`: **ausschließlich** JSON auf stdout (keine Prosa), UTF-8, `ensure_ascii=False`, 2 Leerzeichen Einrückung, abschließender Zeilenumbruch.
- Exit-Codes (beide Unterbefehle): `0` = keine Fehler (Warnungen erlaubt, `naechster` hat einen Schritt), `1` = mindestens ein Fehler / Plan fehlt / kein offener Schritt, `2` = Aufruffehler (unbekannter Unterbefehl, ungültiges `--tag`, `--bundle` ist kein OKF-Bundle).
- `naechster`-Kandidaten sind ausschließlich `offen` und `blockiert`; `läuft`, `wartet` und `erledigt` werden übersprungen. Ausgegeben wird der erste Kandidat in Nummernfolge mit `blockiert_durch` im JSON (bzw. `blockiert durch:` auf stderr) — der Master entscheidet, ob er den Schritt anfasst. Gibt es keinen Kandidaten: `kein offener Schritt`, Exit 1.

### JSON-Schema (Version 1, stabil; alle Schlüssel immer vorhanden)

```json
{
  "version": 1,
  "ok": true,
  "datei": "sessions/tagesplan.md",
  "vorhanden": true,
  "tag": "2026-12-14",
  "stand": "2026-12-14",
  "aktuell": true,
  "anzahl": 5,
  "schritte": [
    {
      "nr": 1,
      "schritt": "A58 P12/P13 Abschluss",
      "aufgabe": "aufgaben/a58-log-archivierung.md",
      "aufgabe_kennung": "A58",
      "rolle": "coder",
      "session": "ses_d8dae9613ffeu0hsilbVVRh467",
      "abhaengig_von": [],
      "parallel_mit": [2],
      "gate": "Review",
      "status": "laeuft",
      "notiz": "Push gesperrt bis Lauf"
    }
  ],
  "naechster": {"nr": 5, "schritt": "A60 P1/P2", "blockiert_durch": []},
  "parallel": [1, 2],
  "blockiert": [{"nr": 3, "schritt": "Zentraler Lauf + Push", "grund": "extern: Lauf ausstehend"}],
  "fehler": [{"nr": 4, "feld": "abhaengig_von", "meldung": "Schritt 7 existiert nicht"}],
  "warnungen": [{"nr": 10, "meldung": "gleiche Aufgabe ohne Parallel mit"}]
}
```

Feldregeln: `datei` = Pfad relativ zum Bundle (`sessions/tagesplan.md`), `null` wenn nicht vorhanden; `stand`/`tag` = `YYYY-MM-DD` oder `null`; `aktuell` = `stand == tag`; `aufgabe`/`aufgabe_kennung`/`session`/`naechster` = `null` wenn nicht zutreffend; `abhaengig_von`/`parallel_mit` = aufsteigend sortierte Integer-Listen (nie `null`); `fehler`/`warnungen`/`blockiert` = Listen (nie `null`); `schritte` nach `nr`, `fehler` nach `nr` sortiert. Keine Zeitstempel, keine Zufallswerte → zwei Läufe auf gleicher Datei liefern byte-identisches JSON.

## Paketübersicht und Reihenfolge

| Paket | Ziel | Voraussetzung | Blockiert durch | Reihenfolge |
|---|---|---|---|---|
| P1 | Format + Initialplan (Daten) | — | — | 1 |
| P2 | Werkzeug `tagesplan.py` + Validator + `--json` | P1-Format steht (schreibt es) | — | 2 (direkt nach/an P1) |
| P3 | Tagesstart-Anbindung | P2 grün | **A58-P13** (hält `tagesstart.py`) | 3a |
| P4 | Regel in beiden `AGENTS.md` | P2 grün (Begriffe) | **A59-P6/P7** (hält `AGENTS.md`) | 3b |
| P5 | Lesender App-Block | P2 grün (JSON-Schema) | **A58-Abschluss** (`overview.py`, `test_overview.py` aus A58) | 3c |
| P6 | Doku, Feature, Log, Index, Verteilung | P1–P5 | — (Doku-Teile nach P2 vorbereitbar) | 4 |
| P7 | Abschluss: zentraler Lauf, Abnahme | P1–P6 | PL-Abnahme | 5 |

**Parallelisierbarkeit**
- **P1 und P2 laufen NICHT parallel:** P1 schreibt die echte Datei, P2 das Werkzeug; der P1-Bestandstest braucht den P2-Parser. Sie sind ein serielles Paar beim selben Owner (Reihenfolge P2-Werkzeuggerüst → P1-Datei → P2-Tests grün). Dateien sind zwar disjunkt (`wissen/sessions/tagesplan.md` vs. `definitions/tools/…`), die **Abhängigkeit** verbietet Parallelität.
- **P3, P4, P5 sind dateidisjunkt** (`tagesstart.py`+`test_tagesstart.py` | `AGENTS.md`+`definitions/AGENTS.md`+`test_agents_regel.py` | `definitions/app/overview.py`+`definitions/app/static/*`+`definitions/app/tests/test_overview.py`, `test_uebersicht_tagesplan.py` (im Repo liegt die App unter `definitions/app/`, verteilt als `app/`)) und dürfen **gleichzeitig** laufen, sobald ihre jeweiligen Blocker (A58-P13 / A59-P6/P7 / A58-Abschluss) gelöst und P2 grün ist.
- **P6 ohne Code-Dateien** ist dateidisjunkt zu P3/P4/P5; die Doku-Teile (Feature, README) dürfen parallel vorbereitet werden, Projekt-Log/Index-Eintrag erst nach P5.
- **P7 läuft allein** (keine Paralleledits, Gesamtlauf).

---

## P1 – Format + Initialplan (Daten, hoch)

**Ziel:** `wissen/sessions/tagesplan.md` existiert im oben definierten Format und ordnet den heutigen Arbeitsstand vollständig und topologisch korrekt ein.

**Betroffene Dateien**
- `wissen/sessions/tagesplan.md` (neu)
- `definitions/tools/tests/test_tagesplan_bestand.py` (neu)
- Kein Spiegel (Wissensdatei wird nicht verteilt).

**Inhalt des Initialplans (AK-12):** A58 P12/P13 (läuft, Push gesperrt), A59 P1 (läuft, AGENTS unangetastet), Zentraler Lauf + Push (blockiert auf A58+A59), A60 P1/P2 (offen, sofort startbar), A53-P3 (blockiert, `extern: A50-Merge in main`), A60 P3/P4/P5 (blockiert, `extern: A58-P13`, `extern: A59-P6/P7`, `extern: A58-Abschluss`). Jede Abhängigkeit zeigt auf eine kleinere Nummer oder `extern:`.

**Testfälle** (TDD: erst Datei `test_tagesplan_bestand.py` rot, dann Datei anlegen)

| Testdatei::Testname | Eingabe | Erwartetes Ergebnis | Exit |
|---|---|---|---|
| `test_tagesplan_bestand.py::test_t1_frontmatter_und_tagesschnitt` | echte `wissen/sessions/tagesplan.md` | Frontmatter `type: Tagesplan` + `stand` ISO; mindestens ein `## YYYY-MM-DD`; neuester Schnitt zuerst | — |
| `…::test_t1_tabelle_hat_neun_spalten` | derselbe Text | jede Tabellenzeile des neuesten Schnitts hat 9 Zellen; Rollen/Gates/Status nur aus den Enums | — |
| `…::test_t1_bestandsplan_pruefung_gruen` | `tagesplan.main(["pruefen","--bundle",<wissen>])` | `0`, stdout enthält `OK:` | 0 |
| `…::test_t1_blocker_und_parallelitaet_abgebildet` | geparster Plan | A53-P3 hat `extern:`-Blocker; A58/A59 sind `parallel_mit`; `naechster` ist ein startbarer Schritt ohne offene Abhängigkeit | 0 |

**Akzeptanzkriterien:** AK-1 (Datei/Form), AK-2 (Felder/Enums), AK-3 (Topologie), AK-12 (Initialplan ordnet A39/A51/A53/A56/A58/A59 ein).

---

## P2 – Werkzeug: Parser, Validator, `naechster`, `--json` (hoch)

**Ziel:** Ein deterministisches, abhängigkeitsfreies CLI validiert den Plan und liefert den nächsten Schritt maschinenlesbar.

**Betroffene Dateien**
- `definitions/tools/tagesplan.py` (neu; nur Standardbibliothek: `argparse`, `json`, `pathlib`, `re`, `datetime`)
- `tools/tagesplan.py` (Spiegel, byte-identisch)
- `definitions/tools/tests/test_tagesplan.py` (neu)

**Öffentliche Python-Schnittstelle** (für P3/P5 importierbar, mit `sys.path`-Muster wie `app/sessions_api.py`):
`lies(wurzel) -> Plan`, `pruefe(wurzel, tag=None) -> dict` (JSON-Schema), `naechster(wurzel, tag=None) -> dict | None`, `main(argv=None) -> int`.

**Voraussetzungen:** P1-Format; liest `wissen/aufgaben/*.md` (`freigabe`, `welle`) und `wissen/wellen/*.md` (`freigabe`) für die Gate-Prüfung.

**Testfälle** (Fixtures in `tmp_path`, je ein Mini-Bundle mit `sessions/tagesplan.md`, `aufgaben/…`, `wellen/…`)

| Testdatei::Testname | Eingabe | Erwartetes Ergebnis | Exit |
|---|---|---|---|
| `test_tagesplan.py::test_t1_gueltiger_plan_ohne_befund` | 3 Schritte, keine Abhängigkeiten | keine `fehler`, `ok = true`, `anzahl = 3` | 0 |
| `…::test_t1_naechster_erster_offener_schritt` | Schritt 2 `erledigt`, 3 `offen` | `naechster.nr == 3`, stdout `Nr 3 – …` | 0 |
| `…::test_t1_naechster_ohne_offenen_schritt` | alle `erledigt` | `naechster = null`, stdout `kein offener Schritt` | 1 |
| `…::test_t2_doppelte_nummer` | `#` = 1, 1, 2 | `fehler` mit `nr=1`, `feld="nr"` | 1 |
| `…::test_t2_springende_nummer` | `#` = 1, 3 | `fehler` mit `feld="nr"`, Meldung nennt 2 | 1 |
| `…::test_t2_unbekannter_status` | Status `fertig` | `fehler`, `feld="status"` | 1 |
| `…::test_t2_falsche_spaltenzahl` | Tabellenzeile mit 8 Zellen | `fehler`, `feld="tabelle"` | 1 |
| `…::test_t3_unbekannte_aufgabe` | Link auf `/aufgaben/gibtsnicht.md` | `fehler`, `feld="aufgabe"` | 1 |
| `…::test_t3_fehlende_plan_datei` | Bundle ohne `sessions/tagesplan.md` | `vorhanden=false`, `datei=null`, `fehler` nicht leer, stdout `Datei fehlt` | 1 |
| `…::test_t3_kaputtes_frontmatter` | ohne `type: Tagesplan` | `fehler`, `feld="frontmatter"` | 1 |
| `…::test_t4_zyklus_mit_pfadangabe` | 1←2, 2←1 | `fehler`, Meldung enthält `1 → 2 → 1` | 1 |
| `…::test_t5_selbstbezug` | Schritt 2 `abhängig von 2` | `fehler`, Meldung `Selbstbezug` | 1 |
| `…::test_t6_erledigt_bei_offener_abhaengigkeit` | 1 `offen`, 2 `erledigt` mit `abhängig von 1` | `fehler`, `nr=2`, `feld="status"` | 1 |
| `…::test_t7_laeuft_ohne_rolle_und_session` | `läuft`, `Rolle/Session = —` | `fehler`, `feld="rolle"` | 1 |
| `…::test_t8_laeuft_ohne_aufgaben_freigabe` | Aufgabe ohne `freigabe: true`, Status `läuft`, Gate `Aufgabe-Freigabe` | `fehler` (nicht Warnung), `feld="gate"` | 1 |
| `…::test_t8b_laeuft_ohne_wellen_freigabe` | Aufgabe frei, `welle: w3`, Welle ohne `freigabe: true` | `fehler`, `feld="gate"` | 1 |
| `…::test_t9_extern_blocker_zaehlt_als_offen` | Schritt `blockiert`, `extern: A50-Merge in main` | `blockiert[0].grund` gesetzt, `naechster.nr` überspringt ihn nicht | 0 |
| `…::test_t10_parallel_wird_ausgewiesen` | 1 und 2 gegenseitig `parallel_mit` | `parallel = [1, 2]`, keine Warnung | 0 |
| `…::test_t10b_gleiche_aufgabe_ohne_parallel_mit` | 1 und 2 gleiche Aufgabe, kein `parallel_mit` | `warnungen` nicht leer, `ok = true` | 0 |
| `…::test_t11_json_schema_stabil` | gültiger Plan, `--json` | exakt die Schlüssel aus dem Schema (Mengenvergleich), `version = 1` | 0 |
| `…::test_t11b_json_bei_fehler` | Plan mit Zyklus, `--json` | `ok=false`, `fehler[0].nr` gefüllt, stdout ist valides JSON | 1 |
| `…::test_t11c_json_ist_deterministisch` | zweimal `pruefen --json` | beide Ausgaben byte-identisch | 0 |
| `…::test_t12_tag_auswahl` | zwei Tagesschnitte, `--tag` auf den älteren | `tag` = gewählter Tag, nur dessen Schritte | 0 |
| `…::test_t12b_ungueltiger_tag_ist_aufruffehler` | `--tag 2026-13-01` bzw. nicht vorhandener Tag | Meldung `Ungültiger Tag` / `Tag nicht vorhanden`, kein JSON | 2 |
| `…::test_t13_spiegel_ist_identisch` | `definitions/tools/tagesplan.py` vs. `tools/tagesplan.py` | Dateien byte-identisch (skip, wenn Spiegel fehlt) | — |

**Akzeptanzkriterien:** AK-2, AK-3, AK-4, AK-5, AK-6 (Gate fail-closed), AK-7 (Validator + Exit 0/1 + `--json`), AK-10 (keine Paketdetails im Plan).

---

## P3 – Tagesstart-Anbindung (hoch, **blockiert durch A58-P13**)

**Ziel:** `tagesstart.py --uebersicht` zeigt den Tagesplan-Kopf und warnt bei fehlendem/veraltetem Plan; `--prompts` nimmt ihn in den Master-Prompt auf.

**Betroffene Dateien**
- `definitions/tools/tagesstart.py` (SOT)
- `tools/tagesstart.py` (Spiegel, byte-identisch)
- `definitions/tools/tests/test_tagesstart.py` (erweitert)
- `tools/tests/test_tagesstart.py` (Spiegel, byte-identisch)

**Voraussetzungen:** P2 grün; **A58-P13 abgeschlossen/merged** (A58 hält `tagesstart.py` bis dahin). Import des Nachbarmoduls `import tagesplan` (gleiches Verzeichnis, kein `sys.path`-Trick nötig).

**Ausgabeform (fest):** Block nach „Letzte Session-Aktivität", vor „Sessions":
```
Tagesplan: sessions/tagesplan.md · Stand 2026-12-14 · 5 Schritte
  Nächster: Nr 5 – A60 P1/P2
  Parallel: Nr 1, 2
  Blockiert: Nr 3 (extern: Lauf ausstehend), Nr 4 (extern: A50-Merge in main)
```
Fehlende Datei → `Tagesplan: fehlt (wissen/sessions/tagesplan.md)` + Warnung; `Stand` ≠ heute → Warnung `Stand 2026-12-13 ist älter als heute`; fehlerhafter Plan → eine Zeile `Tagesplan: <n> Befunde – tagesplan.py pruefen`.

**Testfälle** (`definitions/tools/tests/test_tagesstart.py`)

| Testname | Eingabe | Erwartetes Ergebnis | Exit |
|---|---|---|---|
| `test_t12_uebersicht_zeigt_tagesplan_kopf` | Bundle mit gültigem Plan | Ausgabe enthält `Tagesplan:`, `Stand`, `Nächster: Nr`, `Parallel:` | 0 |
| `…::test_t12_uebersicht_meldet_blockierte_schritte` | Plan mit `blockiert` + `extern:` | Ausgabe nennt Nummer **und** Blockertext | 0 |
| `…::test_t12_uebersicht_warnt_bei_fehlendem_plan` | Bundle ohne `tagesplan.md` | Ausgabe enthält `Tagesplan: fehlt`, `Warnung`; übrige Zeilen unverändert | 0 |
| `…::test_t12_uebersicht_warnt_bei_veraltetem_stand` | `stand` = gestern | `Warnung: Stand … älter als heute` | 0 |
| `…::test_t12_uebersicht_bei_kaputtem_plan_crasht_nicht` | Plan mit Zyklus | `Tagesplan: 1 Befund`, keine Exception | 0 |
| `…::test_t12_master_prompt_enthaelt_tagesplan` | `benoetigte_prompts`, Master-Prompt | Abschnitt `Tagesplan` mit Pfad, Stand, nächstem Schritt | — |
| `…::test_t12_prompt_ohne_plan_bleibt_lauffaehig` | Bundle ohne Plan | Master-Prompt ohne Tagesplan-Abschnitt, kein Fehler | — |
| `…::test_t13_tagesstart_spiegel_identisch` | beide `tagesstart.py` | byte-identisch (bestehender Verteiltest deckt es, hier explizit) | — |

**Akzeptanzkriterien:** AK-8 (Kopf, Warnungen, `--prompts`), AK-5 (nächster Schritt wird aus derselben Logik wie CLI gezogen), AK-7 (Exit 0 trotz Warnung).

---

## P4 – Regel in beiden `AGENTS.md` (mittel, **blockiert durch A59-P6/P7**)

**Ziel:** Die Pflegepflicht steht byte-identisch in SOT und Spiegel; Worker wissen, dass sie den Plan nie schreiben.

**Betroffene Dateien**
- `definitions/AGENTS.md` (SOT)
- `AGENTS.md` (Projektwurzel, byte-identisch)
- `definitions/app/tests/test_agents_regel.py` (erweitert — nach A59-Abschluss, sonst Konflikt mit A59-P1)

**Inhalt (kurz, keine Paketdetails):** Abschnitt „Tagesplan (Master)": Datei `wissen/sessions/tagesplan.md`, Pflege im selben Zug wie Annahme/Beauftragung/Phasenwechsel/Abschluss/Blockade/Tagesstart, Prüfbefehl `python3 tools/tagesplan.py pruefen`, `naechster` als Steuerbefehl, Satz **„Nur der Master schreibt den Tagesplan; Worker führen weiterhin nur `aktuell` in ihrer Aufgabe."**, Verweis auf `docs/agents/…` — kein Duplikat der Paket-/Testfälle.

**Voraussetzungen:** P2 grün (Befehlsnamen stabil); **A59-P6/P7 abgeschlossen** (Single-Writer auf beiden AGENTS-Dateien).

**Testfälle** (`definitions/app/tests/test_agents_regel.py`)

| Testname | Eingabe | Erwartetes Ergebnis | Exit |
|---|---|---|---|
| `test_t9_tagesplan_abschnitt_vorhanden` | beide Regel-Dateien | Abschnitt `Tagesplan` mit Dateipfad, `tagesplan.py pruefen` und Satz zum Single-Writer | — |
| `test_t9_single_writer_satz_woertlich` | beide Dateien | Satz „Nur der Master schreibt den Tagesplan; Worker führen weiterhin nur `aktuell` in ihrer Aufgabe." vorhanden | — |
| `test_t9_regel_dateien_bleiben_identisch` | beide Dateien | byte-identisch (bestehendes Muster T10b) | — |
| `test_t9_keine_paketdetails_in_der_regel` | Regeltext | enthält keine Testfall-/Pakettabellen (kein `P1 –`, kein `T1`) | — |

**Akzeptanzkriterien:** AK-9 (Pflegepflicht, SOT + Spiegel), AK-10 (kein Duplikat).

---

## P5 – Lesender Block in der App-Übersicht (mittel, **blockiert durch A58-Abschluss**)

**Ziel:** Die Übersicht zeigt kompakt nächsten Schritt, parallel Laufendes, Blockiertes und den Dateilink — rein lesend, ohne neuen Endpunkt.

**Betroffene Dateien**
- `definitions/app/overview.py` (neue Funktion `tagesplan_block()`; additiver Schlüssel `tagesplan` in `details()` für den Pfad `sessions/tagesplan.md`)
- `definitions/app/static/js/liste.js` (Rendern im Übersichtszusatz)
- `definitions/app/static/index.html` (Container `uebersicht-tagesplan`)
- `definitions/app/static/style.css` (Block über bestehende `.uebersicht-block`)
- `definitions/app/tests/test_overview.py` (erweitert)
- `definitions/app/tests/test_uebersicht_tagesplan.py` (neu, DOM)
- Kein Spiegel (App wird nicht gespiegelt).

**Technik:** `overview` importiert `tagesplan` aus `tools/` mit demselben `sys.path`-Muster wie `sessions_api.py` (`_WERKZEUGE`), damit Parser/Validator **nicht doppelt** existieren. Kein neuer Flask-Endpunkt: `GET /api/file?path=sessions/tagesplan.md` liefert den Block als additiven Schlüssel `tagesplan` (Felder wie JSON-Schema, verkürzt: `vorhanden`, `stand`, `anzahl`, `naechster`, `parallel`, `blockiert`, `fehler`). Kein `innerHTML`; Text über `textContent`, Link über bestehende Detailnavigation.

**Voraussetzungen:** P2 grün (Schema); **A58 abgeschlossen** (A58-P7 hat `overview.py`/`test_overview.py` angefasst — sonst Dateikonflikt).

**Testfälle**

| Testdatei::Testname | Eingabe | Erwartetes Ergebnis | Exit |
|---|---|---|---|
| `test_overview.py::test_t11_details_liefert_tagesplan_block` | Bundle mit gültigem Plan, `overview.details("sessions/tagesplan.md")` | Schlüssel `tagesplan` mit `stand`, `anzahl`, `naechster.nr`, `parallel` | — |
| `…::test_t11_block_ohne_plan` | Bundle ohne Plan | `tagesplan.vorhanden = false`, keine Exception | — |
| `…::test_t11_block_bei_kaputtem_plan` | Plan mit Zyklus | `tagesplan.fehler` nicht leer, übrige Detailfelder unverändert | — |
| `…::test_t11_kein_neuer_endpunkt` | `app.url_map` | Routenmenge identisch zu vorher (Pin) | — |
| `test_uebersicht_tagesplan.py::test_t11_dom_zeigt_naechsten_und_blockierte` | DOM-Lauf mit `/api/file`-Antwort | Container zeigt `Nächster`, `Parallel`, `Blockiert` als Text | — |
| `…::test_t11_dom_hinweis_bei_fehlendem_plan` | Antwort mit `vorhanden: false` | Hinweis „Tagesplan fehlt" im Container, keine leere Tabelle | — |
| `…::test_t11_dom_ohne_innerhtml` | Quelltextprüfung `liste.js` | kein `innerHTML`/`outerHTML`/`insertAdjacentHTML` | — |

**Akzeptanzkriterien:** AK-11 (Block in der Übersicht, kein Reiter/Endpunkt), AK-10 (nur Zusammenfassung, Link auf die Datei).

---

## P6 – Doku, Feature, Log, Index, Verteilung (niedrig)

**Ziel:** Das Werkzeug ist dokumentiert, verteilt und auffindbar.

**Betroffene Dateien**
- `wissen/features/session-kommunikation.md` (Abschnitt Tagesplan)
- `README.md` (Werkzeugliste + `tagesplan.py`-Beispiele) — `definitions/README.md`, falls dort Werkzeuge gelistet sind
- `definitions/verify.sh` (optional: `tools/tagesplan.py` in die „Projektdateien"-Liste)
- `wissen/log.md` (Projekt-Log-Eintrag)
- `wissen/aufgaben/index.md` (Status/Sichtbarkeit A60)
- `definitions/app/tests/test_tagesplan_doku.py` (neu)

**Voraussetzungen:** P1–P5; Verteilung läuft automatisch über `setup.sh` Abschnitt 4 (`tools/*`), Drift über `test_verteilung.py::test_t7` — daher **keine** neue Spiegelmechanik.

**Testfälle**

| Testname | Eingabe | Erwartetes Ergebnis | Exit |
|---|---|---|---|
| `test_tagesplan_doku.py::test_readme_nennt_werkzeug` | `README.md` | Abschnitt mit `tools/tagesplan.py`, `pruefen` und `naechster` | — |
| `…::test_feature_verlinkt_aufgabe` | Feature-Datei | Link auf `/aufgaben/a60-tagesplan-master.md` und Pfad `wissen/sessions/tagesplan.md` | — |

**Akzeptanzkriterien:** AK-1 (Doku der rolling Datei), AK-8 (Befehle dokumentiert), AK-10 (Verweis statt Kopie), plus bestehender `test_verteilung.py::test_t10` (verify grün).

**Offene Politur aus dem P2-Review (hier mitnehmen, nicht blockierend):**
- nicht als Tagesschnitt erkannte `##`-Überschriften und unmögliche Daten (`2026-02-30`) melden statt still zu verwerfen;
- `--tag`-Default auf `max(tage)` statt auf die erste Sektion stellen;
- doppelte `#`-Nummern in `bekannt` einheitlich auflösen (erstes Vorkommen).

---

## P7 – Abschluss (hoch, nur zentral)

**Ziel:** Nachweis, dass alles zusammen grün ist, und Abnahme.

**Betroffene Dateien:** keine (nur Läufe/Befunde); Ergebnis in dieser Aufgabe.

**Schritte:** `python3 -m pytest definitions/tools/tests/ definitions/app/tests/ -q` (Root-Suite), `bash definitions/verify.sh .` (Exit 0), alle `cmp`-Paare (`tagesplan.py`, `tagesstart.py`), Tester-Szenario (siehe unten), Abnahme durch die Projektleitung, Commit + Push.

**Tester-Szenarien (Moli-Browser / CLI)**
1. Gültiger Plan → `pruefen` zeigt `OK`, `naechster` nennt den erwarteten Schritt; Exit 0.
2. `läuft` ohne `freigabe: true` → `pruefen` Exit 1 mit Gate-Befund (fail-closed).
3. `--json` → valides JSON, Schlüssel wie spezifiziert, zweiter Lauf byte-identisch.
4. Tagesstart mit veraltetem `stand` → Warnung in der Übersicht, Exit 0.
5. App-Übersicht → Block „Tagesplan" mit Nächster/Parallel/Blockiert und funktionierendem Dateilink; ohne Plan Hinweis.

**Akzeptanzkriterien:** AK-12 (Gesamtnachweis), AK-6/AK-7 (Exit-Codes im Lauf), AK-8 (Tagesstart), AK-11 (App).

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

**Q7 – Umfang des Initialplans (Review-Befund M5):** AK-12 nennt A39, A51, A53, A56, A58, A59; der Master-Auftrag für P1 nannte dagegen nur A58, A59, zentralen Lauf, A60 P1/P2, A53-P3, A60 P3/P4/P5. Der angelegte Plan folgt dem Auftrag (8 Schritte, A39/A51/A56 fehlen).
- *Offene Entscheidung:* AK-12 auf „heute aktive Schritte" präzisieren (dann ist der Plan korrekt) **oder** A39/A51/A56 als eigene Schritte mit `extern:`-Blockern ergänzen (dann wächst der Tagesplan um drei Zeilen, die heute nicht startbar sind).
- *Was ich bis zur Antwort tue:* Plan bleibt bei 8 Schritten (Auftragsstand), AK-12 wird in P6 redaktionell präzisiert.
- *Default:* AK-12 präzisieren („nur Schritte, die heute startbar oder aktiv sind; ruhende Aufgaben bleiben in `aufgaben/index.md`"), keine Ergänzung im Tagesplan.

# Ergebnisse
- 2026-12-14 (PM, Arbeitssession A60): **P1 + P2 umgesetzt und committet (lokal, kein Push).**
  Werkzeug `definitions/tools/tagesplan.py` (944 Zeilen, nur Standardbibliothek) mit `lies`/`pruefe`/`naechster`/`main`, Unterbefehlen `pruefen`/`naechster`, `--tag`/`--json`/`--bundle`, Exit 0/1/2, JSON-Schema v1 (14 Schlüssel, deterministisch, `null`-Regeln). `naechster`-Kandidaten nur `offen`/`blockiert`, Blocker im JSON und zusätzlich auf stderr.
  Initialplan `wissen/sessions/tagesplan.md`: 8 Schritte (A58 P12/P13 `wartet`, A59 P1 `läuft`, zentraler Lauf `blockiert`, A60 P1/P2 `läuft`, A53-P3 sowie A60 P3/P4/P5 `blockiert` mit `extern:`-Gründen), `parallel_mit` 1↔2 beidseitig, `stand: 2026-12-14`.
  Tests: `test_tagesplan.py` (T1–T13 + M1–M4 + Soll 1–10 + N1/N2, 48 Unit-Fälle) und `test_tagesplan_bestand.py` (4 Bestandsfälle) → **52 passed** je Seite (Quelle/Spiegel), `test_verteilung.py -k "t7 or t8 or t13 or t14"` 5 passed. `pruefen` → `OK: 8 Schritte, keine Befunde` (Exit 0), `naechster` → `Nr 3 – Zentraler Lauf + Push` + stderr `blockiert durch: Schritt 1 (wartet), Schritt 2 (läuft)` (Exit 0), `--json` zweimal byte-identisch, alle drei Spiegel-Paare `cmp`-identisch.
  Review: Runde 1 → 4 blockierende Befunde (M1 `wartet` als `naechster`, M2 Kodierung/Traceback, M3 Nummern-Hänger, M4 leerer Tagesschnitt) + 10 Soll-Punkte; Runde 2 → M1–M4 behoben, keine Regression, Nachforderungen N2 (`läuft` ohne Aufgabe bei Nicht-Freigabe-Gate) und N1 (Blockerzeile) umgesetzt. Offen (P6, nicht blockierend): Überschriften-Warnung, `--tag`-Default `max(tage)`, doppelte Nummern.
  Nicht angefasst: `tagesstart.py` (P3, blockiert durch A58-P13), `AGENTS.md`/`definitions/AGENTS.md` (P4, blockiert durch A59-P6/P7), `app/overview.py` (P5, blockiert durch A58-Abschluss), `setup.sh`/`verify.sh`/README/Logs (P6). Kein Push, keine Root-Suite, kein `verify.sh`.
- 2026-12-15 (coder, Arbeitssession Agent 1): **P6-Nacharbeit und P7-Nachweis — Lauf 4 grün, `main` gepusht.**
  Lauf-3-Ursache behoben: `definitions/verify.sh` verlangt `tools/tagesplan.py`/`tools/tests/test_tagesplan.py` nicht mehr in der Pflichtliste (optional laut P6-Aufgabe; Fixture-Projekte ohne Tagesplan bleiben grün), `test_tagesplan_doku.py::test_verify_liste_laesst_tagesplan_optional` angepasst, `test_neues_projekt.py::verify_kopie_bauen` kopiert `tagesplan.py` mit (Quelle + Spiegel), `test_tagesplan_bestand.py::test_t1_blocker_und_parallelitaet_abgebildet` akzeptiert A53-Status `erledigt` (Quelle + Spiegel). Spiegel byte-identisch (`cmp` für `test_neues_projekt.py`, `test_tagesplan_bestand.py`, `tools/tagesplan.py` und `tools/tagesstart.py` – alle OK). Tagesstart-Rotation 2026-12-15 (`wissen/sessions/log.md` + `logs/2026-12-15*.md`) mit übernommen.
  Fokussierte Tests: `test_verteilung` t3/t4/t10 plus Fixture-/Bestandsfälle **8 passed** (116 deselected, 16:09 min); restliche Fixture-/Bestandsdateien `test_verify_fallback`, `test_setup_verteilung`, `test_verify_graphify`, `test_tagesplan_doku`, `test_neues_projekt`, `test_tagesplan_bestand` **93 passed** (12:02 min). Commit `f4b4183` auf `main` (kein `--no-verify`, keine fremden Dateien).
  Zentraler Lauf 4 auf `f4b4183` im sauberen Worktree `/tmp/opencode/lauf4` (detached HEAD): `python3 -m pytest -q` → **2590 passed, 0 failed** in 30:28 min (Log `/tmp/opencode/lauf4-pytest.log`); `bash definitions/verify.sh .` → **Exit 0** („Setup vollständig und funktionsfähig.“, Log `/tmp/opencode/lauf4-verify.log`). Push `origin/main` = `f4b41835406373fa570a3132064556b358c984bf` (`git push origin main`, `62f1363..f4b4183`). Status auf `zur Abnahme` gestellt; die Abnahme erteilt die Projektleitung. `wissen/sessions/tagesplan.md` nicht angefasst.
 — Abschnitt „Planung (planner)" mit P1–P7, 50 Testfällen, AK-Zuordnung, Parallelitätsregeln und stabilem CLI/JSON-Schema (Version 1); `task_status: geplant`, `phase: 3 Freigabe`. Keine Umsetzung, kein Push. Offen: Master-Kontrolle der Feinplanung, danach Beauftragung P2-Werkzeuggerüst → P1-Datei (seriell), P3/P4/P5 nach Wegfall ihrer Blocker.
- 2026-12-14 (planner): Feinplan P1–P7 mit Testfällen und AK-Zuordnung ergänzt.
- 2026-12-14 (PM): Aufgabe von der Projektleitung im Chat beauftragt („wir sollten immer einen Tagesplan haben, in dem alle Abhängigkeiten, Aufgaben, Reihenfolge und Parallelität festgehalten werden — das ist eine Aufgabe, die der Master managen muss"). Als **A60** angenommen: Kennung im Titel, Datei `a60-tagesplan-master.md`, Index-Eintrag, `task_status: offen`, `phase: 2 Planung`, **keine Freigabe** (fail-closed). Nächster Schritt: `planner`-Feinplanung nach Q1–Q6; Umsetzung erst nach `freigabe: true`.

- 2026-12-15 (Projektleitung, Chat): **abgenommen.** A60 auf `abgeschlossen` gesetzt, Live-Status geleert; Umsetzung und Nachweise siehe oben (Lauf 4: 2590 passed, `verify.sh` Exit 0).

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

- 2026-12-14 (Master-Kontrolle der Planung): Plan angenommen — Format/CLI/JSON-Schema präzise, Pakete P1–P7 mit Testfällen, Blockern (A58-P13, A59-P6/P7, A58-Abschluss) und Parallelität korrekt; P1+P2 sofort startbar. **Eine Präzisierung:** P5-Dateipfade auf `definitions/app/…` gestellt (ein Root-`app/` gibt es nur im verteilten Zielprojekt). Freigabe der Projektleitung liegt vor → Umsetzung P1/P2 beauftragt.
