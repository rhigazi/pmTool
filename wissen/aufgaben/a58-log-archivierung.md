---
type: Task
title: "A58: Log-Archivierung – alle drei Logs rotieren statt unbegrenzt wachsen lassen"
description: "Alle drei Logs bleiben schlank, ohne dass etwas verloren geht: Das Session-Log rotiert schon täglich beim Tagesstart (A56); Projekt-Log und Entscheidungslog werden bei Wellenabschluss monatsweise in Archivdateien überführt und bleiben in der App sichtbar."
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: normal
assigned_to: planner
feature: /features/session-kommunikation.md
owner: ai
aktuell: ""
freigabe: true
---

# Ziel

Kein Log wächst unbegrenzt, und nichts geht verloren. Die aktiven Dateien bleiben so schlank, dass der Session-Start nicht mehr die ganze Historie lesen muss — die archivierten Einträge bleiben über Archivdateien, App und QMD-Suche erreichbar. Rotiert wird **bei inhaltlichem Abschluss** (Wellen- oder Phasenende), ausgeführt beim darauf folgenden Tagesstart — nicht kalendarisch irgendwann und nicht mitten in einer laufenden Welle.

# Vorschlag der Fragen-Session (2026-12-13)

Die drei Logs werden unterschiedlich behandelt, weil sie unterschiedliche Zwecke haben:

| Log-Datei | Bestand bei Anlage (2026-12-13) | Behandlung |
|---|---|---|
| `wissen/sessions/log.md` | ca. 8 KB, Append-only-Zeilen (Start/Ende/Sperren) | **Unverändert lassen:** Die Rotation existiert bereits (A56): Beim Tagesstart wird die ganze Datei nach `wissen/sessions/logs/<datum>.md` archiviert und geleert (`tools/tagesstart.py`, `rotiere_log`). A58 fasst diese Rotation nicht an, sie läuft nur künftig auch für die anderen Logs zur gleichen Startprozedur. |
| `wissen/log.md` (Update-Log) | ca. 96 KB, 5 Datumsabschnitte (14.11.–13.12.2026) | Abschnitte **abgeschlossener Monate** in `wissen/archiv/log-<YYYY-MM>.md` überführen. Überschriften haben nur ein Datum (`## YYYY-MM-DD`). |
| `wissen/entscheidungen/log.md` | ca. 74 KB, 70 Einträge (53 im November, 17 im Dezember) | Abschnitte **abgeschlossener Monate** in `wissen/entscheidungen/archiv/log-<YYYY-MM>.md` überführen. Überschriften: `## YYYY-MM-DD: Titel`. Diese Datei wächst am schnellsten und wird als erstes rotiert. |

Verbindliche Regeln aus diesem Vorschlag:

- **Rotieren statt leeren oder löschen.** Die aktive Datei behält ihren Kopf (Titel + Formatkommentar) und einen Hinweis auf die Archivdateien; Einträge wandern vollständig ins Archiv.
- **Auslöser ist der Wellen-/Phasenabschluss**, den die Projektleitung bzw. der Master bestätigt — nicht der Monatswechsel allein. Der laufende Monat bleibt immer aktiv, damit keine Welle mitten in der Arbeit zerschnitten wird.
- **Ausführung nur beim Tagesstart** (Master-Session), gleicher Ablauf wie beim Session-Log. Der Tagesstart **zeigt Rotationskandidaten an**, sobald eine Schwelle erreicht ist (Richtwerte, vom `planner` zu bestätigen: mehr als 100 Entscheidungseinträge oder eine aktive Log-Datei über 120 KB), führt die Rotation aber nur nach bestätigtem Wellenabschluss aus.
- **Kein Verlust, keine Duplikate:** Vorher/nachher zählt eine Probe die Einträge (aktiv + Archiv = vorheriger Bestand). Ein zweiter Lauf am selben Tag ist ein No-op; ein bereits vorhandenes Archiv desselben Monats wird fortgeschrieben, nicht überschrieben. Schreiben erfolgt atomar (Temp-Datei + Ersetzen); bei einem Fehler bleibt die aktive Datei unverändert.
- **App bleibt vollständig:** Entscheidungen-Liste und Projekt-Ansicht zeigen aktive **und** archivierte Einträge (neueste zuerst). Die Links zeigen auf die tatsächliche Datei (inkl. Archivpfad) und nutzen die bestehenden Anker aus A38. Bestehende externe Lesezeichen auf den alten Pfad können brechen — dokumentierte, akzeptierte Folge; ein Redirect ist in dieser Aufgabe nicht vorgesehen (der `planner` prüft nur, ob er klein mitbaubar ist).
- **Erster Produktivlauf ist getrennt freizugeben:** Die Umsetzung testet ausschließlich auf Fixture-/Test-Bundles. Das Rotieren der echten Bestands-Logs ist ein eigener Schritt nach dem Abschluss der laufenden Welle und braucht eine gesonderte Freigabe der Projektleitung — vorher liefert der Tagesstart nur einen Bericht (Dry-Run: „diese Einträge würden rotiert“), ohne zu schreiben.
- Nach jeder Rotation wird der QMD-Index aktualisiert, damit die Suche umgehend die Archivdateien findet.

# Akzeptanzkriterien

- **AK-1 (Drei Logs, drei Behandlungen):** Session-Log-Rotation bleibt unverändert die Tagesrotation aus A56; Projekt-Log und Entscheidungslog werden monatsweise rotiert. Keine vierte Logik, kein Löschen.
- **AK-2 (Auslöser Wellenabschluss):** Rotiert werden nur Abschnitte aus Monaten, die vor dem laufenden Monat liegen **und** zu einer abgeschlossenen Welle/Phase gehören. Der laufende Monat bleibt immer vollständig aktiv.
- **AK-3 (Ausführung Tagesstart):** Die Rotation läuft in der Startprozedur (`tools/tagesstart.py`) und wird im Tagesstart-Bericht mit Dateinamen und Eintragszahlen gemeldet. Ohne Wellenabschluss kein Schreiben — auch nicht bei erreichter Schwelle.
- **AK-4 (Kandidaten-Anzeige):** Der Tagesstart meldet die Größenstufe je aktiver Log-Datei — Vorwarnung ab 250 KiB, Hartgrenze ab 300 KiB (Klarstellung 2, 2026-12-13; ersetzt die früheren Richtwerte > 100 Einträge / > 120 KB); die Eintragszahl bleibt Berichtsinfo.
- **AK-5 (Kein Verlust):** Die Zahl der Einträge ist vor und nach der Rotation identisch (aktive Datei + Archivdateien). Archivdatei desselben Monats wird fortgeschrieben; zweiter Lauf ohne neue abgeschlossene Monate ändert nichts.
- **AK-6 (Atomar und sicher):** Schreiben über Temp-Datei + Ersetzen; schlägt das Schreiben fehl, bleibt die aktive Datei unverändert und der Lauf meldet den Fehler statt still zu scheitern.
- **AK-7 (App-Vollständigkeit):** Entscheidungen-Liste und Projekt-Ansicht zeigen aktive Einträge als Liste (neueste zuerst); Archiv-Einträge stehen je Monat in eingeklappten Gruppen (Klarstellung 1, 2026-12-13 — ersetzt „gemischt"); jeder Eintrag verlinkt mit A38-Anker auf seine tatsächliche Datei (Archivpfad korrekt kodiert). Ohne Archivdateien bleibt das Verhalten wie heute.
- **AK-8 (Suche):** Nach der Rotation findet die QMD-Suche die Einträge in den Archivdateien (Index wurde aktualisiert); die Projektleitung kann das gegenprüfen.
- **AK-9 (Erstlauf-Schutz):** Die reale Rotation der Bestands-Logs erfolgt nicht durch die Umsetzung selbst, sondern erst nach gesonderter Freigabe und mit vorherigem Dry-Run-Bericht. Bis dahin schreibt der Mechanismus nur in Test-Bundles.
- **AK-10 (Regeln und Abschluss):** Die Rotationsregel steht byte-identisch in beiden `AGENTS.md`; Kopfkommentare der beiden aktiven Logs verweisen auf die Archivdateien; Doku (README, Vorlage für neue Projekte) ist nachgezogen; Root-Suite grün, Spiegel erzeugt, Stand committed und gepusht.

# Testfälle (TDD, Vorschlag für den planner)

Testdateien: neu `definitions/tools/tests/test_log_rotation.py` (oder in `test_tagesstart.py`, nach dem Dafürhalten des `planner`), ergänzend `definitions/app/tests/test_projekt.py` bzw. `test_log_anker.py` für die App-Ansicht.

- **T1 (Monatsrotation Entscheidungen):** Fixture mit November- und Dezember-Abschnitten, Dezember ist laufender Monat → November landet in `entscheidungen/archiv/log-2026-11.md`, Dezember bleibt aktiv, Eintragszahl vorher = nachher.
- **T2 (Monatsrotation Projekt-Log):** Überschriften nur mit Datum (`## YYYY-MM-DD`) → gleiche Rotation nach `wissen/archiv/log-<YYYY-MM>.md`.
- **T3 (Session-Log unverändert):** Bestehende A56-Tests zur Tagesrotation (`test_tagesstart.py`, T1) laufen unverändert grün — A58 bricht die Session-Log-Rotation nicht.
- **T4 (No-op-Fälle):** Kein abgeschlossener Monat, leere Datei, fehlende Datei → nichts wird geschrieben, kein Fehler.
- **T5 (Idempotenz):** Zweiter Lauf ohne neue abgeschlossene Monate verändert weder aktive Datei noch Archiv (keine Duplikate); findet er einen neuen Monat, hängt er an die passende Monatsdatei an.
- **T6 (App-Ansicht):** Gemischte Liste aktiv + Archiv, neueste zuerst; Link kodiert den Archivpfad korrekt und springt per Anker zum Eintrag (A38-Verhalten bleibt erhalten).
- **T7 (Tagesstart-Bericht):** Schwelle erreicht, Welle offen → Kandidat wird gemeldet, nichts rotiert. Welle abgeschlossen → Rotation läuft und wird mit Dateinamen und Zahlen berichtet. Dry-Run schreibt nichts.
- **T8 (Fehlersicherheit):** Simulierter Schreibfehler → aktive Datei byte-identisch wie vorher, Fehler wird gemeldet.

# Betroffene Dateien (Vorschlag)

- `definitions/tools/tagesstart.py` (und Spiegel `tools/tagesstart.py`) — Kandidaten-Anzeige und Rotationsaufruf in der Startprozedur; bei Bedarf ein eigenes Modul `definitions/tools/log_rotation.py` (Quelle ist immer `definitions/`, `tools/` ist nur der Spiegel)
- `definitions/tools/tests/test_log_rotation.py` (neu) bzw. `definitions/tools/tests/test_tagesstart.py` (ergänzend)
- `definitions/app/static/js/projekt.js` (Entscheidungen-Liste und Projekt-Log über aktive + Archivdateien lesen), ggf. `definitions/app/static/js/detail.js`; Tests `definitions/app/tests/test_projekt.py`, `test_log_anker.py`
- `AGENTS.md` und `definitions/AGENTS.md` (Rotationsregel, byte-identisch)
- `wissen/log.md` und `wissen/entscheidungen/log.md` (Kopfkommentar mit Archiv-Hinweis; eigentliche Rotation der Bestände erst nach gesonderter Freigabe, AK-9)
- `definitions/wissen-vorlage/` (Kopfkommentare der Vorlage-Logs; Archiv-Konvention für neue Projekte)
- `README.md` / `definitions/README.md`, `wissen/features/session-kommunikation.md` (Zugehörige Aufgaben), `wissen/aufgaben/index.md`
- Eintrag im Entscheidungslog bei der Freigabe/Umsetzung (Entscheidung: Auslöser Wellenabschluss, Ausführung Tagesstart)

# Abhängigkeiten & Kontext

- **A56 (Tagesstart, Log-Rotation Session-Log)** muss abgeschlossen sein, bevor A58 umgesetzt wird — beide arbeiten in `tagesstart.py`, also **seriell, nicht parallel**. A58 baut auf `rotiere_log` auf bzw. ergänzt die Startprozedur um die beiden Wissens-Logs.
- **A38 (Log-Anker)** liefert die stabilen Anker und die Sprunglogik, auf denen AK-7 aufbaut; Anker werden aus Überschriften erzeugt, deshalb dürfen Überschriften beim Rotieren **nicht** verändert werden.
- **A57 (Fragen-Kanal)** ist keine Abhängigkeit, aber der Anlass dieser Aufgabe kam aus der Fragen-Session; die hier dokumentierten Default-Annahmen stehen bewusst im Vorschlag, damit die Planung nicht blockiert ist.
- Bestandszahlen bei der Anlagenprüfung (2026-12-13): `wissen/log.md` ca. 96 KB / 5 Abschnitte, `wissen/entscheidungen/log.md` ca. 74 KB / 70 Einträge, `wissen/sessions/log.md` ca. 8 KB. Der `planner` prüft die Zahlen bei der Feinplanung erneut.
- Größen-Grenze: Beim Session-Start werden `features.md`, `entscheidungen/log.md` und die Aufgabenübersicht gelesen (`AGENTS.md`, Session-Start) — genau diese Kontextkosten senkt die Rotation.

# Offene Punkte für den planner

- Endgültige Schwellenwerte für die Kandidaten-Anzeige (AK-4) festlegen und begründen.
- Parser-Grenzfälle klären: Abschnitte ohne Datumsüberschrift, Einträge, die über Monatsgrenzen verweisen, Reihenfolge „neueste zuerst“ beim Zusammenführen mehrerer Monatsdateien in der App.
- Prüfen, ob die Lese-API Archiv-Unterverzeichnisse (`archiv/`) ohne Pfadschutz-Konflikt ausliefert oder ob ein kleiner Server-Eingriff nötig ist.
- Entscheiden, ob Tagesstart oder ein eigenes kleines Modul die Rotationslogik trägt (Vorschlag: eigenes Modul, Tagesstart ruft nur auf).

# Feinplanung (TDD)

Leitplanken: Quelle der Wahrheit ist `definitions/`; `tools/` ist der Spiegel (Drift-Test T7 in `test_verteilung.py`). Neue Tests liegen unter `definitions/tools/tests/` (Basisnamen repo-weit eindeutig) bzw. im bestehenden App-Harness (`definitions/app/tests/test_projekt.py`, `test_overview.py`). Keine neuen Abhängigkeiten (stdlib + pytest). Getestet wird ausschließlich auf Fixture-Bundles unter `tmp_path`.

## Präzisierungen des Masters (2026-12-13)

**Klarstellung 1 – Rahmen:** Geltungsbereich alle drei Logs (`sessions/log.md`, `log.md`, `entscheidungen/log.md`); das Session-Log ist nicht ausgenommen, seine Schnittlogik ist aus A56 fertig und wird nur wiederverwendet (kein Doppel-Rotieren). Gemeinsamer Rahmen für die Wissens-Logs: Bericht/Trockenlauf ist Default, Schreiben nur mit `--rotieren-bis <Stichtag>` durch den Master nach bestätigtem Wellenabschluss, Zählprobe, atomar, idempotent, Bericht je Zieldatei. Ablage nach Eintragsmonat; Stichtag ist der Auslöser. App: Archiv-Einträge je Monat eingeklappt.

**Klarstellung 2 – Größen (ersetzt die 100-KB-Schwelle):** Session-Log wird jeden Tagesstart geleert/neu angelegt (max. ein Tag aktiv), Default wie A56 = Vortag archivieren („Löschen ohne Archiv" ist nur eine ausdrücklich vom Master freizugebende Ausnahme, kein Umsetzungsziel). Wissens-Logs: Gesamtbestand darf wachsen, harte Grenze 300 KiB je Datei, Vorwarnung ab 250 KiB. Wissens-Log ist Fundstelle: kurze Einträge + Links auf die kanonische Zieldatei; Bestand wird nicht umgeschrieben, beim Split unverändert übernommen (A38-Anker bleiben).

**Klarstellung 3 – QMD-only für den Modellkontext:** Wissens-Logs und Archive werden ausschließlich über QMD gesucht (`suche`/`frage`, dann `hole`/`mehr`), nie vollständig oder per Volltext-grep in den Modellkontext gelesen. Session-Start liest nur `wissen/index.md` plus gezielte QMD-Anfragen. Maschinelles Parsen durch deterministische Werkzeuge (Rotation, Tests) ist ausdrücklich erlaubt. App-Ansicht unverändert.

**Klarstellung 4 – Entscheidungslog-Schema:** genau ein Eintrag je Entscheidung, Überschrift exakt `## YYYY-MM-DD: <Kernsatz>`, Pflichtfelder `Aufgabe` (Link oder `keine Aufgabe (Projektleitung)`), `Kontext` (neu), `Entscheidung`, `Begründung`, `Auswirkung`; Revision = neuer Eintrag mit Verweis, der alte bleibt Historie; gilt für neue Einträge ab Umsetzung, Bestand wird nicht nachträglich umgeschrieben; Suche nur via QMD.

**Klarstellung 5 – Split, Eintrag-Kontext, Revision, Session-Log-Kopf:** Split und Archivieren sind getrennte Mechanismen (AK-12); `hole --eintrag` liefert nur einen Eintrag (AK-13); ersetzte Einträge erhalten genau eine Statuszeile (AK-14); neu angelegtes Session-Log startet mit Standardkopf; `rg` nur als Notfall bei fehlendem/veraltetem QMD-Index.

**Auflösung der Überschneidungen (transparent):** Die 100-KB-Schwelle und der >100-Einträge-Trigger aus Klarstellung 1 entfallen (Größenlogik 250/300 KiB maßgeblich; Eintragszahl bleibt Berichtsinfo). Die Monatsablage bleibt Gruppierung und Dateinamenschema, ergänzt um Fortsetzungsdateien. Der Stichtag filtert das Archivieren; der mechanische Split braucht keinen Stichtag und keinen Wellenabschluss (Klarstellung 5 ersetzt insoweit „Split erst nach Wellenabschluss"). Das Session-Log behält den A56-Archivpfad; Dry-Run-Default und das `--rotieren-bis`-Gate gelten für das Archivieren der Wissens-Logs.

## Vorab-Recherche (2026-12-13, nur lesend)

- **`wissen/log.md`:** 5 Datumsabschnitte (2026-11-14, 11-15, 11-16, 12-12, 12-13), alle Überschriften exakt `## YYYY-MM-DD`; ca. 96 KB (letzte Messung 2026-12-13 aus der Aufgabe; in dieser Sitzung nicht neu messbar – Shell gesperrt, Abschnittszahl per grep bestätigt). Unter 250 KiB.
- **`wissen/entscheidungen/log.md`:** 70 Einträge (`## YYYY-MM-DD: Titel`), davon 53 im November und 17 im Dezember (per grep bestätigt); ca. 74 KB. Unter 250 KiB. Felder der Bestandseinträge: `**Entscheidung:**`, `**Begründung:**`, `**Auswirkung:**`.
- **`rotiere_log` (A56, bleibt unverändert):** `definitions/tools/tagesstart.py:135-154` hängt das Session-Log an `sessions/logs/<datum>.md` an (`:149-152`) und leert die Quelle per `write_text("")` (`:153`); Aufruf in `fuehre_aus` (`:540-543`); CLI-Default `rotation=not args.keine_rotation` (`:623-628`). A56-Tests `definitions/tools/tests/test_tagesstart.py:176-204` rufen `rotiere_log` direkt auf und bleiben unverändert grün.
- **Session-Log-Kopf:** `wissen/sessions/log.md:1-5` – `# Session-Log`, Beschreibung, `Format: - <ISO-Zeitstempel> <Ereignis>`. Dieser Kopf geht beim Leeren heute verloren (`:153`).
- **Lese-API/Pfadschutz:** `GET /api/file` → `overview.details` (`definitions/app/server.py:87-92`, `definitions/app/overview.py:62-111`); `okf_bundle.resolve_path` (`definitions/app/okf_bundle.py:54-77`) verbietet absolute Pfade und `..`, erlaubt Unterverzeichnisse. `archiv/log-YYYY-MM.md` ist ohne Serveränderung lesbar; reserviert sind nur `index.md`, `log.md`, `features.md` (`:21`).
- **Archiv-/Teile-Liste für die App:** `/api/overview` würde sie liefern, aber `definitions/app/tests/test_projekt.py:131-134` pinnt `projekt.js` auf ausschließlich `/api/file` (A14). Deshalb kleiner Server-Eingriff ohne neuen Endpunkt: `overview.details` liefert zusätzlich `fortsetzung` und `archiv` (P7).
- **A38-Anker:** `definitions/app/static/js/detail.js:91-94` (nur `[a-z0-9-]`, max. 80), `:207-227` (`erstelleAnker`), `:229-241` (`erstelleAnkerVergabe`, Duplikate `-2`, `-3` …). `projekt.js:24-50` vergibt Anker über alle H2 je Datei, `:106` baut `#/detail/<kodierter Pfad>#<anker>`, `:184` trennt `unterpunkt#anker`.
- **QMD:** `definitions/tools/qmd_wissen.py:200-215` erzeugt die Collection `wissen` mit `path: wissen/` und `pattern: "**/*.md"` (`:209-210`) → `archiv/` und Fortsetzungsdateien sind abgedeckt. Die generierte `.qmd/index.yml` ist gitignored und existiert in diesem Checkout nicht → Annahme mit Prüfschritt. `update` (FTS; `:382`, `:460-461`), `aktualisieren` (mit Embeddings; `:418-419`, `:508`), `hole`/`mehr` (`:400-408`).

## Entscheidungen der Feinplanung

- **(a) Eigenes Modul – bestätigt:** `definitions/tools/log_rotation.py`; `tagesstart.py` ruft nur auf. Zusätzlich `definitions/tools/log_schema.py` für das Entscheidungslog-Schema. Begründung: kleine, eigenständig testbare Bausteine, `tagesstart.py` bleibt auf Integrationsblöcke beschränkt.
- **(b) Größen-Grenzen:** `VORWARNUNG_BYTES = 250 * 1024`, `HARTE_GRENZE_BYTES = 300 * 1024` (Klarstellung 2). Die 100-KB-Schwelle ist vollständig ersetzt.
- **(c) Parser und Dateien:** Kopf bleibt aktiv; Streutext gehört zum Vorgängerabschnitt; Datei ohne Datums-H2 = No-op; Eintragsdatum = H2-Datum; CRLF erhalten; Abschnitte wandern byte-identisch; Teile je Log werden zusammengeführt, per exaktem Text dedupliziert, nach Datum absteigend sortiert und in Teile ≤ 300 KiB partitioniert (Teil 1 = neuester Inhalt). Fortsetzungsdateien `log-2.md`, `log-3.md` … (aktiv); Archivdateien `archiv/log-<YYYY-MM>.md`, `-2.md` … (archiviert).
- **(d) Schreib-Gates:** Mechanischer Split läuft automatisch beim Tagesstart (keine inhaltliche Auswahl, alle Teile bleiben aktiv). Archivieren nur mit `--rotieren-bis <Stichtag>` nach bestätigtem Wellenabschluss; Standard ist der Trockenlauf-Bericht. Erstlauf der Bestandsarchivierung nur nach PL-Freigabe (AK-9).
- **(e) Ersetzt-Format (AK-14):** alter Eintrag, letzte Zeile, mit Leerzeile davor: `- **Ersetzt durch:** [YYYY-MM-DD: Kernsatz](#<anker-neu>)`; neuer Eintrag nach `Kontext`: `- **Ersetzt:** [YYYY-MM-DD: Kernsatz](#<anker-alt>)`. Einzige Umschreib-Ausnahme, Kerntext bleibt davor byte-identisch. Fragment-Links gelten für dasselbe Dokument; nach Split/Archiv können sie ins Leere zeigen – das dokumentiert der Kopfkommentar, stabil bleibt Datum + Kernsatz (QMD).
- **(f) `hole --eintrag` (AK-13):** `hole <dokument> --eintrag <anker>` gibt ausschließlich den Abschnitt mit diesem A38-Anker aus (Python-Spiegel von `detail.js:212-241`).

## Voraussetzungen (Gates)

- **Gate A – A56:** erst nach abgeschlossenem und gepushtem A56 umsetzen (gleiche Datei `tagesstart.py`, seriell). Stand 2026-12-13: A56 `in Umsetzung`.
- **Gate B – Freigabe:** `freigabe: true` für A58 durch die Projektleitung. Aktuell `false`.
- **Gate C – AK-9:** Archivierung der Bestands-Logs erst nach gesondertem Dry-Run-Bericht und PL-Freigabe; bis dahin nur Fixture-Bundles.

## P1 – Rotationskern: Parser und Bestandsaufnahme

- **Ziel:** `log_rotation.py`: `zerlege_log(text) → (kopf, abschnitte)` (`{"monat", "datum", "text"}` in Dateireihenfolge), `zaehle_eintraege(text)` (H2 mit ISO-Datum, `## YYYY-MM-DD` und `## YYYY-MM-DD:`), `stichtag_filter(abschnitte, stichtag)`, Monatsgruppierung, `erstelle_anker(text)` als Python-Spiegel von A38.
- **Dateien:** `definitions/tools/log_rotation.py` (neu), `definitions/tools/tests/test_log_rotation.py` (neu).
- **Testfälle (Basis T1/T2/T4; AK-5):** Erkennung Nov/Dez, Streutext, leere/undatierte Datei, CRLF, Stichtag inklusive (`≤`), Zähler zählt nur Datums-H2, Anker-Fälle (Umlaute, Kürzung 80, Fallback, Duplikate `-2`).
- **Abhängigkeiten:** keine.
- **Fertig wenn:** `test_log_rotation.py` grün, `tagesstart.py` unverändert.

## P2 – Mechanischer Split (AK-12, Split-Teil)

- **Ziel:** `splitte(pfad, jetzt=None, schreibe=None) → dict`: ist eine aktive Wissens-Logdatei (Teil 1 oder Fortsetzung) > 300 KiB, werden Einträge an Eintragsgrenzen in Teile ≤ 300 KiB umverteilt; alle Teile bleiben aktiv (`log.md`, `log-2.md`, …), Kopf nur in Teil 1, übrige Teile enthalten nur Abschnitte verbatim. Kein Stichtag, kein Wellenabschluss, keine inhaltliche Auswahl. Report je Datei mit Bytes vorher/nachher, Einträgen je Teil, Fehler.
- **Dateien:** `log_rotation.py`, `test_log_rotation.py`.
- **Testfälle:** Datei > 300 KiB → alle Teile ≤ 300 KiB an Eintragsgrenzen; alle Teile aktiv (kein Pfad unter `archiv/`); Überschriften byte-identisch; Zählprobe aktiv vorher = aktiv nachher; zweiter Lauf No-op; Kopf nur in Teil 1; ein Einzeleintrag > 300 KiB → Fehler ohne Schreiben (nicht zerlegbar, A38).
- **Abhängigkeiten:** P1.

## P3 – Archivieren nach Stichtag (AK-12, Archiv-Teil; AK-1, AK-2, AK-5)

- **Ziel:** `archiviere(pfad, archiv_verzeichnis, stichtag, jetzt=None, trockenlauf=True, schreibe=None) → dict`: alle Einträge mit Datum ≤ Stichtag wandern aus allen aktiven Teilen in Monatsarchive (Ablage nach Eintragsmonat), Fortsetzungsdateien je Monat bei > 300 KiB im Archiv; laufender Monat bleibt aktiv, soweit nicht ≤ Stichtag. Report je Zieldatei.
- **Dateien:** `log_rotation.py`, `test_log_rotation.py`.
- **Testfälle:** **T1** (Nov+Dez, Stichtag 2026-11-30 → Nov nach `entscheidungen/archiv/log-2026-11.md`, Dez bleibt, Zählprobe), **T1b** (Stichtag 2026-12-13 → auch Dez ≤ 13. nach `log-2026-12.md`, spätere bleiben), **T2** (Projekt-Log analog), **T4** (kein Treffer/leer/fehlend → nichts geschrieben), **T5b** (Archiv wird fortgeschrieben, Sortierung bleibt), Archiv-Fortsetzungsdatei, Gesamtbestand bleibt (aktiv + Archiv wächst).
- **Abhängigkeiten:** P1, P2 (Teile sind Eingabe).

## P4 – Atomarität, Idempotenz und Fehlersicherheit (AK-5, AK-6)

- **Ziel:** atomares Schreiben (Temp-Datei + `os.replace`), Teile von hinten nach vorn schreiben, dann die aktive Datei; Dedup verhindert Doppel-Anhängen; Fehler laut im Report; `schreibe` injizierbar; Alles-oder-nichts je Datei.
- **Dateien:** `log_rotation.py`, `test_log_rotation.py`.
- **Testfälle:** **T5** (zweiter Lauf No-op), **T8** (Schreibfehler → aktive Datei byte-identisch, Fehler gemeldet), **T5c** (Archiv-Schreiben scheitert → aktiv unverändert, Wiederholung ohne Duplikat/Verlust), Zählprobe schlägt bei Abweichung laut fehl.
- **Abhängigkeiten:** P2, P3.

## P5 – Vorwarnung und Hartgrenze (AK-4)

- **Ziel:** `kandidat(pfad) → dict | None` mit `{"datei", "bytes", "eintraege", "stufe": "vorwarnung" | "hartgrenze"}`; gilt für aktive Teile und Archivteile.
- **Dateien:** `log_rotation.py`, `test_log_rotation.py`.
- **Testfälle:** 250 KiB exakt → keine Vorwarnung, ein Byte mehr → „vorwarnung"; 300 KiB exakt → keine Hartgrenze, ein Byte mehr → „hartgrenze"; Archivteil über Grenze wird gemeldet; fehlende Datei → `None`.
- **Abhängigkeiten:** P1.

## P6 – Tagesstart-Rahmen für alle drei Logs (AK-1, AK-3, AK-9; Klarstellung 5 Punkt 4)

- **Ziel:** `tagesstart.py` importiert das Modul. `erzeuge_uebersicht` (`:360-421`) zeigt Vorwarnung/Hartgrenze je Log, ohne zu schreiben. `fuehre_aus` (`:526-556`): (1) Session-Log über den bestehenden A56-Aufruf genau einmal je Lauf (kein zweiter Aufruf, keine Neuimplementierung; nach erfolgreicher Rotation wird der Standardkopf in die geleerte Datei geschrieben – `rotiere_log` bleibt unangetastet, A56-Tests unverändert grün); (2) mechanischer Split der Wissens-Logs automatisch; (3) Archivieren nur mit dem neuen Flag `--rotieren-bis <YYYY-MM-DD>` (Parser `:559-589`), sonst Trockenlauf. Bericht je Zieldatei mit Zahlen, Fehler via `log_zeile`, Exitcode 1 bei fehlgeschlagenem Schreiben, Exit 2 bei ungültigem Stichtag. QMD-Index-Aktualisierung nach jedem Schreiben (P8).
- **Dateien:** `definitions/tools/tagesstart.py`, `definitions/tools/tests/test_tagesstart.py`.
- **Testfälle:** **T7** (Vorwarnung 250 KiB ohne Schreiben; mit `--rotieren-bis` Archivierung, Bericht je Zieldatei; ohne Flag kein Archiv-Schreiben; ungültiger Stichtag Exit 2), **T7b** (Session-Log genau einmal rotiert – Aufrufzähler/Archivinhalt; `--keine-rotation` wirkt weiterhin nur dort; neue Session-Log-Datei enthält Standardkopf und keine alten Einträge), **T3** (A56-Tests `:176-204` unverändert grün), Split läuft auch ohne Flag, Fehlerfall Exitcode.
- **Abhängigkeiten:** P2–P5; **erst nach A56-Abschluss** (Gate A).

## P7 – App: aktive Teile + Archiv eingeklappt (AK-7; Klarstellung 5 Punkt 1)

- **Ziel:** `overview.details` liefert zusätzlich `fortsetzung` (aktive Teile ohne die angefragte Datei, aufsteigend) und `archiv` (Archivteile, Schlüssel Monat + Teilnummer aufsteigend), jeweils über `okf_bundle.resolve_path` geprüft. `projekt.js`: `parseEntscheidungen(markdown, pfad = ENTSCHEIDUNGEN_PFAD)` abwärtskompatibel; die Entscheidungen-Ansicht lädt aktive Teile und zeigt deren Einträge wie heute (ausgeklappt), je Archivmonat eine eingeklappte Gruppe (`<details>/<summary>` ohne `open`, Monat + Anzahl), aufklappbar mit Links inkl. A38-Anker auf die tatsächliche Archivdatei. Projekt-Unterpunkt `log`: aktive Teile inline, Archivmonate eingeklappt. Unlesbares Archiv → Hinweis, aktive Liste bleibt. Kein neuer Endpunkt.
- **Dateien:** `definitions/app/overview.py`, `definitions/app/static/js/projekt.js`, `definitions/app/tests/test_projekt.py`, `definitions/app/tests/test_overview.py`, ggf. `test_log_anker.py`.
- **Testfälle:** **T6** (aktive Teile sichtbar; Archivmonate standardmäßig eingeklappt; Aufklappen zeigt Einträge; Link kodiert Archivpfad und Anker; Fortsetzungsdatei richtig einsortiert; ohne Archive wie heute); Server `fortsetzung`/`archiv` vorhanden/leer/Pfadschutz; Endpunkt-Pin bleibt grün.
- **Abhängigkeiten:** P1; parallel zu P6 möglich.

## P8 – QMD-Indexpflege und Archiv-Findbarkeit (AK-8; Klarstellung 3)

- **Ziel:** Nach jedem Schreiben (Split oder Archivierung) löst `tagesstart.py` `qmd_wissen.py update` über den Nachbarn im Werkzeugverzeichnis aus (best effort, Timeout); Erfolg → Logzeile, QMD fehlt/Fehler → Hinweiszeile „Index nicht aktualisiert – Master muss nachholen" ohne Abbruch. Voraussetzung im Plan festgehalten: Collection `wissen` mit `pattern: "**/*.md"` deckt `archiv/` ab (Quelle `qmd_wissen.py:209-210`; `.qmd/index.yml` gitignored → vor dem Test per `qmd_wissen.py info`/`status` lesend prüfen).
- **Dateien:** `tagesstart.py`, `test_tagesstart.py`, `test_qmd_wissen.py` (Integration, Skip ohne QMD).
- **Testfälle:** **AK-8 als ein Testfall mit zwei Asserts:** nach Split/Archivierung + Index-Update ist ein archivierter Eintrag per `suche` gefunden **und** per `hole` im Inhalt des Archivabschnitts geholt; Update-Aufruf nur nach Schreiben (Monkeypatch), nicht im Trockenlauf; Hinweis bei fehlender CLI.
- **Abhängigkeiten:** P6.

## P9 – `hole --eintrag` (AK-13; Klarstellung 5 Punkt 2)

- **Ziel:** `qmd_wissen.py hole <dokument> --eintrag <anker>` gibt ausschließlich den Abschnitt mit passendem A38-Anker aus (`--json` kompatibel); ohne `--eintrag` Verhalten wie heute.
- **Dateien:** `definitions/tools/qmd_wissen.py`, `definitions/tools/tests/test_qmd_wissen.py`.
- **Testfälle:** Fixture mit drei Einträgen → `--eintrag` des mittleren liefert nur diesen (Texte der anderen fehlen in der Ausgabe); unbekannter Anker → Fehlerhinweis, kein Volltext-Fallback.
- **Abhängigkeiten:** P1 (Anker-Funktion); parallel zu P6/P8 möglich.

## P10 – Entscheidungslog-Schema und Revision (AK-11, AK-14; Klarstellungen 4/5)

- **Ziel:** `log_schema.py`: `pruefe_eintrag(abschnitt) → list[str]` prüft Überschrift `## YYYY-MM-DD: <Kernsatz>` und die Pflichtfelder `Aufgabe` (Link oder `keine Aufgabe (Projektleitung)`), `Kontext`, `Entscheidung`, `Begründung` (tolerant `Begruendung`), `Auswirkung`; erkennt Revisionen (`Ersetzt:`-Verweis) und die angehängte `Ersetzt durch:`-Statuszeile. Kein Tagesstart-Zwangscheck (Altbestand würde dauerhaft mahnen) – der Parser ist die maschinelle Prüfung für Tests/Review. Kopfkommentar der Vorlage (`definitions/wissen-vorlage/entscheidungen/log.md`) beschreibt Überschrift, fünf Pflichtfelder, Fallback und Revisions-Regel; die aktive `wissen/entscheidungen/log.md` folgt nur im AK-9-Rahmen.
- **Dateien:** `definitions/tools/log_schema.py` (neu), `definitions/tools/tests/test_log_schema.py` (neu), `definitions/wissen-vorlage/entscheidungen/log.md`.
- **Testfälle:** genau ein Eintrag je Entscheidung erkannt; fehlendes Pflichtfeld je Feld gemeldet; Fallback `keine Aufgabe (Projektleitung)` gültig; Revision: alter Eintrag hat genau eine `Ersetzt durch:`-Zeile, Kerntext davor byte-identisch, neuer Eintrag enthält Rückverweis; Zählprobe zählt `## YYYY-MM-DD:`-Überschriften (Eintrag mit mehreren Feldern zählt einmal).
- **Abhängigkeiten:** P1; parallel zu P6–P9 möglich.

## P11 – Regeln und Doku (AK-10; Klarstellungen 2/3/4/5)

- **Ziel:** byte-identisch in `AGENTS.md` + `definitions/AGENTS.md`: Session-Start nur `wissen/index.md` + QMD (Volltext-Lesen/grep der Wissens-Logs untersagt; `rg` nur als Notfall, wenn `qmd status`/`doctor` fehlschlägt); Drei-Log-Rahmen; Session-Log-Archiv-Default; `--rotieren-bis` nur durch Master nach Wellenabschluss; 250 KiB Vorwarnung/300 KiB Hartgrenze; Split ≠ Archivieren; Fundstellen-Prinzip; Entscheidungslog-Schema (Felder, Revision); App-Archive eingeklappt; QMD-Update. Kopfkommentare der aktiven Logs und der Vorlage-Logs (`archiv/log-<YYYY-MM>(-N).md`, Schema); `README.md`/`definitions/README.md` (Tagesstart, QMD-Nutzung) und `wissen/features/session-kommunikation.md` nachziehen.
- **Dateien:** `AGENTS.md`, `definitions/AGENTS.md`, `wissen/log.md`, `wissen/entscheidungen/log.md`, `definitions/wissen-vorlage/log.md`, `definitions/wissen-vorlage/entscheidungen/log.md`, `README.md`, `definitions/README.md`, `wissen/features/session-kommunikation.md`.
- **Testfälle:** `cmp AGENTS.md definitions/AGENTS.md` byte-identisch; `definitions/verify.sh`; Doku-Stichproben (Session-Start-QMD, Notfallklausel, 250/300 KiB, Fundstelle, Schema).
- **Abhängigkeiten:** P6–P10.

## P12 – Erstlauf der Bestandsarchivierung (Dry-Run-Bericht → PL-Freigabe → Ausführung)

- **Ziel:** AK-9: nach bestätigtem Wellenabschluss Trockenlauf-Bericht an die Projektleitung, dann mit `--rotieren-bis <Stichtag>` ausführen; QMD-Aktualisierung gegenprüfen; Archive in der App öffnen (eingeklappt). Session-Log läuft unverändert über A56.
- **Dateien:** `wissen/log.md`, `wissen/entscheidungen/log.md`, entstehende Archivdateien.
- **Testfälle:** manuell (Moli/App); Beleg Eintragszahl vorher/nachher und Dateigrößen im Bericht.
- **Abhängigkeiten:** P11, Wellenabschluss, ausdrückliche PL-Freigabe. **Kein Teil der Umsetzung.**

## P13 – Abschluss

- **Ziel:** Spiegel `definitions/tools/` → `tools/` (Drift-Test T7), Root-Suite und `definitions/verify.sh` zentral, Commit/Push nach Freigaben; PM/documenter pflegen Status, Feature-Doku und Entscheidungslog.
- **Dateien:** alle geänderten + `tools/log_rotation.py`, `tools/log_schema.py`, `tools/tagesstart.py`, `tools/qmd_wissen.py`.
- **Testfälle:** vollständige Root-Suite, `definitions/verify.sh`, Drift.
- **Abhängigkeiten:** P1–P12.

## Datei-Überschneidungen (für die Vergabe)

- P1–P5: `log_rotation.py` + `test_log_rotation.py` → strikt seriell.
- P6/P8: `tagesstart.py` + `test_tagesstart.py` → seriell zueinander, nach A56.
- P9: `qmd_wissen.py` + `test_qmd_wissen.py` → parallel zu P6/P8.
- P10: `log_schema.py` + Test + Vorlage-Log → parallel zu P6–P9.
- P7: App-Dateien → parallel zu P6/P8/P9.
- P11: Doku (nach P6–P10); echte Logs berührt auch P12 → P12 nach P11.
- P13: alles.

# P12 – Dry-Run-Bericht (2026-12-14, noch ohne Ausführung)

Trockenlauf über `tools/tagesstart.py` (ohne `--rotieren-bis`, also Berichtspfad) und direkt über `log_rotation.archiviere(..., trockenlauf=True)`; die echten Logs blieben byte-identisch (Größe und MD5 vor/nach geprüft, `geschrieben: false`).

**Vorgeschlagener Stichtag:** `2026-11-30` (letzter Tag des Vormonats). Damit bleibt der laufende Dezember aktiv.

| Log | Größe vorher | Einträge vorher | davon ≤ 2026-11-30 | entstehendes Archiv | Einträge aktiv danach | Größe aktiv danach |
|---|---|---|---|---|---|---|
| `wissen/log.md` | 97.944 B | 5 (Nov 3 / Dez 2) | 3 | `wissen/archiv/log-2026-11.md` (83.725 B, 3 Einträge) | 2 | 14.219 B |
| `wissen/entscheidungen/log.md` | 84.514 B | 78 (Nov 53 / Dez 25) | 53 | `wissen/entscheidungen/archiv/log-2026-11.md` (53.084 B, 53 Einträge) | 25 | 31.431 B |

- **Kein Split nötig:** beide Dateien liegen unter der Vorwarnung (250 KiB); `kandidat()` meldet nichts.
- **Kein Verlust:** Zählprobe je Datei `5 → 5` bzw. `78 → 78` (aktiv + Archiv), `verworfen`/`duplikate`/`entfallen` = 0, `zaehlprobe_ok: true`.
- **Nur ein Archiv je Log:** beide Monatsarchive bleiben unter 300 KiB → keine `-2.md`-Fortsetzung.
- **QMD:** Die Collection `wissen` deckt mit `pattern: "**/*.md"` auch `archiv/` ab (`.qmd/index.yml`); nach der echten Ausführung ruft der Tagesstart `qmd_wissen.py update` einmal auf, der Erfolg wird per `suche` + `hole --eintrag` gegengeprüft (AK-8).
- **Session-Log:** unverändert über A56 (2.751 B), nicht Teil von P12.
- **App:** nach der Ausführung erscheinen die November-Einträge als eingeklappte Monatsgruppe (P7). Offene Folgepunkte für den Erstlauf: `archiv/` aus `/api/overview`/Scan heraushalten und schreibschützen, Archivteile erst beim Aufklappen laden.
- **Hinweis:** Der Projekt-Log-Eintrag `2026-11-14` ist sehr groß (der Nov-Anteil von `log.md` sind 83.725 B bei nur 3 Einträgen) — nach der Archivierung bleibt dieser Block im Archiv, aktiv bleibt nur Dezember.

**Ausführung bleibt offen (AK-9):** Der Lauf auf `wissen/log.md` und `wissen/entscheidungen/log.md` erfolgt erst nach Sichtung dieses Berichts und bestätigtem Wellenabschluss, dann durch den Master mit `--rotieren-bis 2026-11-30`.

# Ergebnisse

- 2026-12-13 — Fragen-Session (PM): Vorschlag erarbeitet und als A58 angelegt. Status `offen`, nicht freigegeben (Freigabe ist Menschen-Recht). Nächster Schritt: `planner` feint die Planung aus, danach wartet die Aufgabe auf die Freigabe der Projektleitung; Umsetzung erst nach Abschluss von A56 (gleiche Dateien) und nach Freigabe.
- 2026-12-13 — Fragen-Session: Aufgabe auf Weisung der Projektleitung an den Master übergeben (Postfach-Nachricht `20261213T113713412182Z-ses_d91050a25ffePiDJaKGNyS56q8`, Art `auftrag`, zugestellt in die Master-Inbox). Der Master übernimmt die weitere Steuerung: nach A56-Abschluss `planner` beauftragen, dann Freigabe bei der Projektleitung einholen.
- 2026-12-13 – planner: Feinplanung P1–P13 ergänzt (Split ≠ Archivieren, 250 KiB Vorwarnung/300 KiB Hartgrenze, `--rotieren-bis` nur durch den Master, QMD-only-Regel, Entscheidungslog-Schema, `hole --eintrag`, Ersetzt-Statuszeile, Session-Log-Standardkopf). Umsetzung wartet auf A56-Abschluss und `freigabe: true`; Bestandsarchivierung nur nach PL-Freigabe (AK-9).
- 2026-12-13 – Worker-Session „A56 – Tagesstart“ (`ses_d9108b143ffeZRKBWkGPRf3DtE`): Gate B bestätigt (`freigabe: true` in dieser Datei, Entscheidungslog-Eintrag vom 2026-12-13, Defaults Session-Log-Archiv + Entscheidungslog-Schema mitbestätigt). Diese Session ist für A58 zuständig, beauftragt aber KEINE Umsetzung und keinen Code, solange Gate A offen ist (Fixture-Fix durch A54 + neuer Zentral-Lauf + Push, PL-Entscheid 1a). Wartet auf Master-Anweisung nach Gate A; kein Push durch diese Session.
- 2026-12-13 – Tagesschluss (Worker-Session „A56 – Tagesstart“): Parkpunkt P3 erreicht, keine neuen Pakete gestartet. Committet: P1 `264ad8c`, P2 `7015f82` (gepusht in `f1896fc`), P2-Fix `16931f4` (lokal, vorne), P3 in diesem Tagesschluss-Commit lokal committet (kein Push; Hash per Master-Postfach gemeldet). P3-Stand: `archiviere` mit Trockenlauf-Default, Monatsarchiv-Schema `log-<YYYY-MM>.md` / `log-<YYYY-MM>-2.md` …, Fortschreiben + Dedup, Gesamt-Zaehlprobe; fokussiert gruen: `test_log_rotation` 42 passed je Seite (31 alt + 11 neu), Nachbar `test_tagesstart` 21 passed. Offen/naechste Schritte morgen: P3 Review/Test-Gegenpruefung nachholen (wie P2), dann P4 Atomaritaet/Idempotenz (inkl. `schreibe`-Seam-/Loeschreihenfolge-Vormerkung aus P2-Review), danach P5–P11 (AGENTS-Teil P11 koordiniert nach A54-P7 `109c388`, keine Parallel-Edits an gemeinsamen Dateien), P12/P13 nur zentral nach Freigaben. Keine volle Kette durch A58 allein, kein Push ohne neuen zentralen Lauf + Master-Freigabe.
- 2026-12-13 – Master (Chat-Freigabe der Projektleitung über die Fragen-Session, Postfach `20261213T125306221523Z` + Bestätigung `20261213T125335034601Z`, beide quittiert): **Gate B erteilt** — `freigabe: true` gesetzt. Defaults ausdrücklich bestätigt: Session-Log-Vortagsarchivierung bleibt (kein Löschen ohne Archiv), Entscheidungslog-Schema mit Pflichtfeldern Aufgabe/Kontext/Entscheidung/Begründung/Auswirkung. Umsetzung erst nach Gate A (gepushter A56-Stand nach Fixture-Fix via A54 + neuem Zentral-Lauf; PL-Entscheid 1a von 12:52). Zuständige Session: A56 (`ses_d9108b143ffeZRKBWkGPRf3DtE`, seriell über `tagesstart.py`).
- 2026-12-14 (Master): **Arbeitsauftrag an die neue A58-Session `ses_d8dae9613ffeu0hsilbVVRh467` gesendet** (Postfach `art: auftrag` + Push). Basis ist der Backup-Stand `sicherung/tagesschluss-2026-12-13` (`35630b0`; lokaler `main` bleibt bis zum grünen Zentral-Lauf auf `f1896fc`). Auftrag: P3-Gegenprüfung (Review/Test wie bei P2) → P4 Atomarität/Idempotenz → P5–P10, jeweils fokussiert (eigener Code + direkte Nachbarn), lokale Commits erlaubt, **kein Push, keine volle Root-Suite, kein `verify.sh`** (zentral vor dem Push). P11 nur Doku; der AGENTS-Teil bleibt pausiert, bis die Projektleitung entschieden hat, ob A59 (AGENTS verschlanken) das Paket übernimmt. P12/P13 nur nach ausdrücklicher Master-/PL-Freigabe. Meldungen per Postfach an den Master `ses_d8db526efffeUj92LZd4HqtS5D`.
- 2026-12-14 – tester (unabhängige Gegenprüfung P1–P3, Branch `sicherung/tagesschluss-2026-12-13`): Bestandslauf grün (`test_log_rotation` 42 passed je Seite, Nachbar `test_tagesstart` 21 passed je Seite). Eigene Suite 43 Fälle, 42 grün. **P1 vollständig verifiziert.** Zwei Befunde: (1) **T4-Verletzung P3:** `archiviere(..., trockenlauf=False)` schreibt die aktive Datei auch bei `migriert=0` um (Sortierung/Leerzeilen, `geschrieben=True`) — Fix: aktive Datei nur bei `migriert > 0` schreiben, T4-Fixture mit ≥ 2 aufsteigenden Einträgen; (2) **P2-Auslöser:** `splitte` schreibt auch Dateien weit unter 300 KiB um, wenn die Reihenfolge nicht absteigend ist → beim Tagesstart würden beide echten Logs ohne Platzgewinn umsortiert — Fix: Split nur oberhalb der Hartgrenze. Keine Repo-Änderung durch den Tester.
- 2026-12-14 – reviewer (P1–P3): **P1 freigabefähig; P2/P3 Nachbesserung nötig.** Kritisch **K1:** `_fuehre_zusammen` dedupliziert global auch *innerhalb* einer Datei → zwei echte textgleiche Einträge werden zu einem (stiller Verlust, Zählprobe bleibt „ok"). Major **M1:** Zählprobe mengenbasiert (`set`) statt Multiset und in `splitte` ganz fehlend; **M3:** `_verbinde` setzt nur `\n`, nach Umsortierung klebt die nächste H2 am Vorgänger; **M2:** Testlücken (kanonische Ein-Eintrag-Fixtures) haben die zwei Tester-Bugs verdeckt. P4-Zusatz: atomar (Temp + `os.replace`), Teile hinten→vorn, aktive Datei zuletzt, `entferne` injizierbar, Idempotenz nach Teilfehler, Multiset-Probe vor dem Schreiben, Fehlervertrag `geschrieben=False`+`fehler`. Alle Befunde an den laufenden coder weitergegeben (P2/P3-Fix + P4 + P5).
- 2026-12-14 – coder (P4+P5 + P2/P3-Fix): T4-Schreibgate (nur bei `migriert>0`), Split nur oberhalb Hartgrenze, K1 (Dedup nur dateiübergreifend), M1 (Counter-Multiset-Probe in `splitte` und `archiviere`, vor dem Schreiben durchgesetzt), M3 (Blocktrenner `\n\n`/`\r\n\r\n`), P4 (atomar Temp+`os.replace`, Teile hinten→vorn, aktive Datei zuletzt, `entferne`-Seam, Rechte-Erhalt), P5 (`kandidat`, 250/300 KiB). `test_log_rotation` **60 passed je Seite**, Nachbarn `test_tagesstart` 21, `test_log_schema` 21, `test_qmd_wissen` 32 je Seite. Kein Commit; Review-Runde 2 läuft.
- 2026-12-14 – reviewer (P9/P10): **kein kritischer Befund, beide Pakete im Kern freigabefähig.** P10 major: **M1** `log_schema` ignoriert Codezäune (Feld im Doku-Beispiel maskiert fehlendes Feld; Zählung falsch), **M2** fehlende Abschnittsgrenze (Felder eines zweiten Eintrags maskieren den ersten). P9 minor: N1 Ankerbasis nur H2 (praktisch unkritisch: beide Logs nur H1+H2, dokumentieren), N2 `hole --eintrag` hängt unnötig an QMD-Index, N3 Anker-Normalisierung, N4 Dateifehler → `QmdError`, N6 `--vollpfad` wirkungslos. P10 minor: N8 `-2`-Anker im Revisionsverweis, N9 Leerraum-Toleranz, N10/N11 Docstrings, N14 Kopfkommentar ergänzen. Fixes: log_schema + Vorlage laufen jetzt, qmd_wissen-Fixes nach P6/P8 (gemeinsame Testdatei).
- 2026-12-14 – coder (P6+P8): `tagesstart.py` importiert `log_rotation`; Übersicht zeigt `kandidat`-Stufen je aktivem Teil (rein lesend); `fuehre_aus` rotiert das Session-Log genau einmal über den unveränderten `rotiere_log`-Aufruf und schreibt danach den Standardkopf; automatischer Split; Archivierung nur mit `--rotieren-bis <YYYY-MM-DD>`, sonst Trockenlauf-Bericht; Bericht je Zieldatei, Fehler zusätzlich ins Tagesstart-Log, Exit 1 bei Schreib-/Entfernfehlern, Exit 2 bei ungültigem Stichtag; QMD-Update einmal je Lauf nach Schreibvorgängen (Timeout, best effort, Hinweiszeile ohne Abbruch). Fokussiert **126 passed je Seite** (tagesstart/qmd/log_rotation), A56-Tests unverändert, AK-8-Integration real gelaufen.
- 2026-12-14 – reviewer (P4/P5, Runde 2): P4/P5 in geprüfter Form freigabefähig, M3 sauber, Tester-Befunde behoben. **K1a kritisch:** `_familienabschnitte` dedupliziert weiterhin *innerhalb* einer Fortsetzung (Teil ≥ 2) — der Split erzeugt den Zustand selbst; zweiter Lauf verliert eine Kopie. **K1b/M1:** Zählprobe bildet die Erwartung mit derselben Dedup-Funktion → Kreuz-Dedup unsichtbar („3 vorher, 2 nachher", Probe ok). Fix beauftragt: Snapshot der vorherigen Teile, Roh-Multiset-Erwartung mit ausgewiesenem `verworfen`/`entfallen`, zweiter-Lauf-Test. Minors: `entfernt`-Semantik, `zaehlprobe_ok`-Angleichung, Temp-Aufräumen, breitere Seam-Fehler, Split-Trigger auf max. Teilgröße. P5-Grenzen exakt bestätigt. **Hinweis außerhalb A58:** `test_verteilung.py::test_t3_verteilte_tools_tests_laufen` scheitert, weil im temporären Zielprojekt `graphify-out/graph.json`/Skill fehlen (Umgebungs-/Verteilungsproblem, nicht log_rotation) — für den zentralen Lauf relevant.
- 2026-12-14 – reviewer (P6/P8): **nicht abnahmefähig in diesem Stand.** Major 1: `_rotiere_wissens_logs` setzt `geschrieben` aus `bool(split["teile"])` — `teile` wird schon beim Planen gefüllt, daher ruft jeder Tagesstart nach dem ersten Split `qmd_wissen.py update` auf und protokolliert fälschlich „Index aktualisiert". Major 2: **Spiegel-Drift** durch parallele P4/P9-Änderungen (Drift-Test rot; vor Abnahme Spiegel erneuern). Minors: Stichtag nur in CLI validiert (`fuehre_aus` schreibt vor dem Fehler), „Letzte Session-Aktivität" zeigt nach Rotation den Kopf, No-op-Split wird als echter Split berichtet, Trockenlauf-Stichtag = heute suggeriert laufenden Monat, Übersicht ohne Session-Log, `stat()`-Race, `INDEX_TIMEOUT=120`, Testlücken (12a–g). Fixes beauftragt; Befund 10 (Kopf landet im Tagesarchiv) wird als akzeptiert dokumentiert.
- 2026-12-14 – documenter (P11 Doku-Teil): `README.md`, `definitions/README.md` („Die drei Logs": Session-Log-Archiv + Standardkopf, 250/300 KiB, Split ≠ Archiv, `--rotieren-bis` nur Master nach Wellenabschluss, QMD-Update/Hinweis, QMD-only + `hole --eintrag`, App-Archiv eingeklappt); Kopfkommentare in `wissen/log.md`, `wissen/entscheidungen/log.md`, `definitions/wissen-vorlage/log.md` (Schema, Größen, Fundstelle, byte-identische Abschnitte); neuer Abschnitt in `wissen/features/session-kommunikation.md`. AGENTS.md/definitions/AGENTS.md unberührt (A59). Anker/Überschriften unverändert; QMD-Update gelaufen. **Nacharbeit:** README-Wortlaut „ohne Flag: Stichtag = heute" an P6-Fix #6 anpassen (Vormonatsletzter/„würden migriert").
- 2026-12-14 – reviewer/coder (P6/P8-Nachfix): `geschrieben` kommt nur aus tatsächlichem Schreiben (No-op löst kein QMD-Update aus, Bericht „Split unverändert"), Stichtag wird am Anfang von `fuehre_aus` validiert (API wie CLI), „Letzte Session-Aktivitaet" ignoriert Kopfzeilen, Trockenlauf nutzt Vormonatsletzten + Konjunktiv/„(geplant)", Übersicht um `sessions/log.md` erweitert, `stat`-Race abgefangen, `INDEX_TIMEOUT=60` + `--kein-index`, Tests 12a–g. `test_tagesstart` **44 passed je Seite**, `test_qmd_wissen` 41 je Seite; committet `a15c983` inkl. Fixture `verify_kopie_bauen` (kopiert `log_rotation`).
- 2026-12-14 – coder (P7 App): `overview.details` liefert `fortsetzung`/`archiv` (pfadgeprüft, sortiert), `projekt.js` lädt aktive Teile und zeigt je Archivmonat eingeklappte `<details>`-Gruppen mit A38-Links, Projekt-Log-Unterpunkt analog, unlesbares Archiv nur Hinweis; `test_overview.py` neu (9), `test_projekt.py` +7 (T6), `test_arbeitsstand.py` Schlüsselmenge ergänzt. 281 + 46 Tests im P7-Surface grün; Review läuft.
- 2026-12-14 – reviewer (P7): **keine blockierenden Code-Befunde.** Felder/Sortierung/Pfadschutz/eingeklappte Monate/Anker-Links/Abwärtskompatibilität/kein neuer Endpunkt erfüllt; Endpunkt-Pin grün; `test_arbeitsstand`-Schlüsselmenge sauber additiv (fremder `sperre`-Eintrag erhalten). Minors: (1) Archivteile werden eager geladen (nach P12 bis ~7 MB), (2) unlesbarer Monatsteil ersetzt lesbare Einträge, (3) „eingeklappt"-Test prüft nur Attribut, (4) Sortierung beruht auf Konvention, (5) doppeltes Fehlerband/fehlender Hinweis bei aktivem Teil, (6) Archivordner wird vor Pfadschutz betreten, (7) führende Nullen, (8) `archiv/` erscheint in `/api/overview` und ist schreibbar (nach P12 klären), (9) CSS/Asymmetrie. AK-7/AK-4 im Aufgabentext an die Klarstellungen angepasst (aktiv als Liste, Archiv je Monat eingeklappt; 250/300 KiB). #2/#3/#5/#6/#7/#9 werden jetzt behoben; **#1 (lazy loading), #4 (defensive Datumssortierung) und #8 (Archiv in Overview/Schreibschutz) als Folgepunkte für P12/nach P12 vorgemerkt.**
- 2026-12-14 – coder (P7-Minors): `overview.py` härten (Archivteile ohne führende Null, `fortsetzung`-Dedup, Archivordner via `resolve_path`), `api.js` `getJsonLeise` (kein globales Fehlerband), `projekt.js` zeigt bei Teilfehler lesbare Einträge **plus** Hinweis, lokale Hinweise für fehlende aktive Teile, `monat`-lose Teile überspringen, eigener Archiv-Leertext, CSS `.archiv-monat`, DOM-Harness `open`-Property. Fokussiert **299 passed** (overview 12, projekt 75, arbeitsstand 42, detail 61, static 71, api_lesen 38), Endpunkt-Pin unverändert. Committet `ea01129`. A58 P1–P11 damit umgesetzt; offen nur zentraler Lauf/Push (Master) und P12 (PL-Freigabe) sowie die Folgepunkte lazy loading/defensive Sortierung/`archiv/`-Overview.
- 2026-12-14 (Freigabe der Projektleitung, Chat): **„freigegeben"** für den Rest von A58 (P12/P13). Aufgaben-Gate `freigabe: true` ist gesetzt, keine Wellen-Bindung (`wissen/wellen/` führt A58 nicht). **Auslegung:** P12-**Dry-Run-Bericht** (Eintragszahl/Dateigrößen, Stichtagsvorschlag) ist freigegeben und wird vorgelegt; die **Ausführung** der Bestandsarchivierung auf den echten Logs bleibt an den bestätigten Wellenabschluss und die Sichtung des Berichts gebunden (AK-9, „kein Teil der Umsetzung"). P13: Spiegelung `definitions/tools/` → `tools/` und Doku-Abschluss dürfen vorbereitet werden; Root-Suite + `definitions/verify.sh` laufen **einmal zentral** durch den Master, Push nur durch den Master.
- 2026-12-14 – PM (P12 Dry-Run): Bericht erstellt (Stichtag 2026-11-30; `log.md` 5→2 Einträge/14.219 B, Archiv 3 Einträge/83.725 B; `entscheidungen/log.md` 78→25/31.431 B, Archiv 53/53.084 B; Zählprobe ok, kein Split, QMD deckt `archiv/`). Echte Logs unverändert (Größe/MD5 geprüft). **Ausführung bleibt an Berichtssichtung + Wellenabschluss gebunden (AK-9).**
- 2026-12-14 – PM (P13-Vorbereitung): Spiegel `definitions/tools/` → `tools/` geprüft — byte-identisch für `log_rotation.py`, `log_schema.py`, `tagesstart.py`, `qmd_wissen.py` und die vier Testdateien; `diff -rq definitions/tools tools` ohne Befund (Drift-Test T7 grün). Doku-Abschluss (Feature-Doku, Entscheidungslog) ergänzt. **Offen für P13:** Root-Suite + `definitions/verify.sh` zentral durch den Master, danach Push; Erstlauf-Ausführung nach Sichtung; Folgepunkte lazy loading/defensive Sortierung/`archiv/`-Overview+Schreibschutz.

- 2026-12-14 (Ausführung durch den Master, nach Sichtung des Trockenlauf-Berichts und Freigabe „ausführen"): `python3 tools/tagesstart.py --keine-rotation --keine-bereinigung --rotieren-bis 2026-11-30` ausgeführt. **Ergebnis:** `wissen/log.md` 97.944 B → 14.219 B (2 Einträge aktiv), `wissen/archiv/log-2026-11.md` 83.725 B (3 Einträge); `wissen/entscheidungen/log.md` 87.054 B → 33.971 B (27 Einträge aktiv), `wissen/entscheidungen/archiv/log-2026-11.md` 53.084 B (53 Einträge). Zählprobe 5 = 2+3 und 80 = 27+53, keine Duplikate/Verluste, kein Split. **Offener Nachlauf für P13:** `archiv/` in `/api/overview` sichtbar + schreibgeschützt, Lazy-Loading der Archivteile, defensive Datumssortierung; danach Root-Suite + `definitions/verify.sh` zentral.

- 2026-12-14 – coder (P13-Nachlauf, App-Archiv; Basis `976987c`): wiederhergestellten WIP-Stand geprüft und die drei offenen Folgepunkte abgeschlossen. **(1) `archiv/` sichtbar und schreibgeschützt:** `okf_bundle.ist_archiv`/`ist_reserviert` sperren jeden Pfad unterhalb eines `archiv`-Ordners (casefold, Symlink über Roh- und Zielpfad geprüft), `overview.details` meldet `schreibgeschuetzt: true`, Nachtrag/Meta/Freigabe enden mit 403; `scan` bleibt namensbasiert, damit Archive in der Übersicht sichtbar bleiben. **(2) Lazy Loading:** die eingeklappte Monatsgruppe lädt ihre Teile erst beim ersten Aufklappen. **(3) Defensive Datumssortierung:** `sortiereNachDatum` (ISO-Validierung, stabil, ungültige Daten ans Ende) für aktive Einträge **und** je Archivmonat über mehrere Teile. Review (Subagent) urteilte **abnahmefähig** ohne kritische/major-Befunde; die vier Minors umgesetzt: Archivsortierung nach Datum, Wiederholung nach komplettem Ladefehler (`laedt`-Flag, `geladen` erst nach Erfolg, Inhalt per `replaceChildren`), `ARCHIV_ORDNER` aus `okf_bundle` als einzige Quelle, schreibweisenunabhängige Archivordner-Suche. Tests grün: `test_projekt` 84, `test_overview`/`test_okf_bundle`/`test_schreibschuetzt_server` 116, Nachbarn (Liste/Detail/Static/API-Lesen/Log-Anker/Arbeitsstand) 304. Lokal committet, **kein Push** (zentraler Lauf beim Master; dort zwei fremde Befunde: `test_tagesplan_bestand::test_t1…` und `test_verteilung::test_t10_dev_repo_verify_gruen` — nicht aus A58).
- 2026-12-14 – reviewer (Gegenprüfung `63613ff`): **freigabefähig**, alle vier Minors korrekt, regressionfrei, Tests nicht tautologisch (Idempotenz, `summary`-Erhalt, Hinweis-Ersetzung belegt). Nur Kosmetik offen: drei Leerzeilen (E303), Titel „(0 Einträge)" im Fehlerfall (liest sich wie „leer"), `casefold`-Symmetrie in `okf_bundle`. Diese drei Nits umgesetzt (Fehlerfall zeigt jetzt den nackten Monat, `test_t6_aufklappen_mit_unlesbarem_monat…` entsprechend gepinnt); Testlauf 200 passed. Kein Push.
- 2026-12-15 (Projektleitung, Chat): **abgenommen.** A58 auf `abgeschlossen` gesetzt, Live-Status geleert; Umsetzung und Nachweise siehe oben (Lauf 4: 2590 passed, `verify.sh` Exit 0).
