---
type: Task
title: "A65: Tagesplan-Bestandstest an neue Tagesschnitte anpassen"
description: "Der Bestandstest test_tagesplan_bestand.py bricht, sobald ein neuer Tagesschnitt oben im Tagesplan steht. Er soll die historischen Schritte A53/A58/A60 gezielt im Schnitt 2026-12-14 prüfen, ohne die Prüftiefe zu verlieren."
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: niedrig
assigned_to: coder
feature: /features/okf-projekt-manager-spa.md
owner: ai
aktuell: ""
freigabe: true
---
# Ziel
`definitions/tools/tests/test_tagesplan_bestand.py` schlägt seit dem Tagesplan-Schnitt 2026-12-18 fehl: `test_t1_blocker_und_parallelitaet_abgebildet` sucht die historischen Schritte A53 (P3), A58 und A60 im **neuesten** Tagesschnitt, sie stehen aber im Schnitt 2026-12-14. Dadurch ist auch `bash definitions/verify.sh .` rot. Der Test soll wieder grün sein und auch künftige Tagesschnitte nicht mehr brechen.

# Akzeptanzkriterien
- **AK-1 (Historischer Schnitt):** Der Bestandstest prüft die A53-/A58-/A60-Schritte und ihre Blocker-/Parallelitätsaussagen am Tagesschnitt `2026-12-14` (z. B. über den `tag`-Parameter von `tagesplan.pruefe`) oder sucht den Schnitt, der diese Schritte enthält. Die Prüftiefe bleibt erhalten; nichts wird auskommentiert, übersprungen oder abgeschwächt.
- **AK-2 (Zukunftsfest):** Ein zusätzlicher neuer Tagesschnitt oben im Tagesplan bricht den Bestandstest nicht mehr (die Format-/Tabellenprüfungen prüfen weiterhin den neuesten Schnitt).
- **AK-3 (Keine Regression):** `wissen/sessions/tagesplan.md` und `wissen/sessions/log.md` werden nicht geändert; keine Produktdateien außer dem Test (und ggf. Test-Hilfen). `python3 -m pytest definitions/tools/tests/test_tagesplan_bestand.py -q` und `bash definitions/verify.sh .` laufen grün.
- **AK-4 (Doku/Log):** Verlauf in dieser Aufgabe, kurzer Eintrag in `wissen/log.md`; kein neuer Eintrag im Entscheidungslog nötig (Nacharbeit).

# Kontext
- Befund aus A64 P5 (documenter): `test_tagesplan_bestand.py::test_t1_blocker_und_parallelitaet_abgebildet` und `test_verteilung.py::test_t10_dev_repo_verify_gruen` rot; Ursache ist der Tagesplan-Schnitt 2026-12-18 (`7955b51`), nicht A64.
- `tagesplan.pruefe(bundle, tag=...)` unterstützt einen Tages-Schnitt; der Test nutzt ihn bisher nicht. `test_tagesplan_bestand.py` ist ein Bestandstest am echten `wissen/`.
- Projektleitung hat im Chat einer eigenen Nacharbeit A65 mit `freigabe: true` zugestimmt.

# Fragen an die Projektleitung
Keine. Festgelegter Default: historischer Prüfschnitt 2026-12-14 (oder dynamisch der Schnitt mit den Schritten), Formatprüfungen weiter am neuesten Schnitt.

# Freigabe
`freigabe: true` — ausdrücklicher Chat-Auftrag der Projektleitung vom 2026-12-18 (Antwort „A65 anlegen und freigeben“ auf die PM-Rückfrage zum roten Bestandstest). Keine Wellen-Zuordnung.

# Planung

**Ansatz:** Kleinster robuster Fix nur im Bestandstest. `test_t1_blocker_und_parallelitaet_abgebildet` bindet sich explizit an den historischen Schnitt `2026-12-14`: `tagesplan.pruefe(bundle, tag="2026-12-14")` und beide `tagesplan.main(["naechster", ...])`-Aufrufe (inklusive `kein offener Schritt`-Zweig) mit `--tag 2026-12-14`. Formatprüfungen (`frontmatter`, `neun Spalten`, `bestandsplan_pruefung_gruen`) bleiben am neuesten Schnitt. `definitions/tools/tagesplan.py` bleibt unverändert; `tag` und `--tag` existieren bereits. Geprüft: Schnitt `2026-12-14` liefert `OK: 10 Schritte, keine Befunde`, `naechster` dort Exit 1 (`kein offener Schritt`) — deshalb muss der `None`-Zweig den historischen Tag an die CLI geben.

**P1 (hoch, 1 Datei, kein Konflikt): Historischen Schnitt im Bestands-T1 verankern**
- Datei: `definitions/tools/tests/test_tagesplan_bestand.py`
- Änderung: In `test_t1_blocker_und_parallelitaet_abgebildet` `bericht = tagesplan.pruefe(bundle, tag="2026-12-14")` setzen und beiden `tagesplan.main(["naechster", ...])`-Aufrufen `"--tag", "2026-12-14"` ergänzen. Prüfungen (Status A53-P3, Blocker, Parallelität A58/A60-P4, `naechster`-Kandidat inkl. Blockergrund) bleiben unverändert.
- Testfall (Red → Green): `python3 -m pytest definitions/tools/tests/test_tagesplan_bestand.py::test_t1_blocker_und_parallelitaet_abgebildet -q` — vorher rot (`A53 P3 fehlt im Tagesplan`), nachher grün; alle vier Tests der Datei grün. Verifikation: `python3 -m pytest definitions/tools/tests/test_tagesplan_bestand.py -q` und `bash definitions/verify.sh .`.
- Szenario/Abnahme: Neuer Tagesschnitt oben in `wissen/sessions/tagesplan.md` ändert weder Formatprüfungen (prüfen weiter `abschnitte[0]`) noch den historischen T1-Blocker-Test.

**Risiken:** Das Datum `2026-12-14` ist fest verdrahtet; wird der Schnitt später aus `tagesplan.md` entfernt, schlägt der Test bewusst laut fehl (gewollt, statt still zu überspringen). Kein Eingriff in Tagesplan-Dateien, Log oder Produktcode.

# Verlauf
- 2026-12-18 planner: Befundanalyse (`pruefe`/`naechster` mit `tag`/`--tag` vorhanden; historischer Schnitt hat keinen offenen Schritt) und Plan P1 erstellt; Status `geplant`, Phase `3 Freigabe`.
- 2026-12-18 coder: P1 umgesetzt — `test_t1_blocker_und_parallelitaet_abgebildet` bindet `tagesplan.pruefe(bundle, tag="2026-12-14")` und beide `naechster`-CLI-Aufrufe (inkl. `kein offener Schritt`) an `--tag 2026-12-14`; Formatprüfungen bleiben am neuesten Schnitt, Spiegel `tools/tests/test_tagesplan_bestand.py` per `setup.sh --force` nachgezogen. Tests: `definitions/tools/tests/test_tagesplan_bestand.py` 4 passed, `definitions/tools/tests/test_verteilung.py::test_t7` 1 passed, `bash definitions/verify.sh .` Exit 0. Commit `297f4ed` (nicht gepusht).
- 2026-12-18 reviewer: **FREIGEGEBEN** — keine kritischen/mittleren Befunde; niedriger Hinweis: fester Prüfschnitt `2026-12-14` ist laut Plan gewollt, der `naechster`-Zweig „Kandidat offen/blockiert“ ist in diesem Bestand nicht mehr erreichbar (verhaltensgleich, kein Fehler). AK-1..AK-3 erfüllt, Quelle und Spiegel byte-identisch, 4 passed.
- 2026-12-18 PM: Abschluss — P1 umgesetzt und geprüft (`297f4ed`), `test_tagesplan_bestand.py` 4 passed, `test_t7` 1 passed, `bash definitions/verify.sh .` Exit 0; `task_status: zur Abnahme`, `phase: 7 Dokumentation`, `aktuell: ""`; Index/Projekt-Log nachgezogen.
- 2026-12-18 (Projektleitung, Chat): **abgenommen** — `task_status: abgeschlossen`, `phase: 8 Abgeschlossen`, `aktuell: ""`.
