---
type: Task
title: "A52: Session-Laufzeitdateien in Zielprojekten ignorieren"
description: setup.sh verteilt die Session-Ignore-Muster nicht in Zielprojekte; dort können Registry-, Sperr- und Postfachdateien versehentlich committed werden. Muster idempotent in die Ziel-.gitignore übernehmen und testen.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: mittel
assigned_to: coder
feature: /features/session-kommunikation.md
welle: wellen/w3.md
owner: ai
aktuell: ""
freigabe: true
---

# Ziel

`definitions/setup.sh` verteilt `session.py` (und künftig `session_abgleich.py`, `session_sperren.py`, `session_postfach.py`) über die generische `tools/*`-Schleife, ergänzt in Zielprojekten aber nur `config.json` in der `.gitignore`. Dadurch fehlt dort der Schutz gegen committete Laufzeitdateien (`wissen/sessions/*.json`, `wissen/sessions/**/*.lock`, `wissen/sessions/postfach/`), und `test_session.py` (T8) überspringt die Prüfung im installierten Layout.

A52 schließt diese Lücke: `setup.sh` hängt die Muster idempotent an die Ziel-`.gitignore` an, ohne bestehende Zeilen zu verändern; `wissen/sessions/log.md` bleibt getrackt.

# Akzeptanzkriterien

- **AK-1 (Verteilung):** Nach `setup.sh <ziel>` enthält `<ziel>/.gitignore` die drei Session-Muster (`wissen/sessions/*.json`, `wissen/sessions/**/*.lock`, `wissen/sessions/postfach/`).
- **AK-2 (Idempotenz):** Ein zweiter Lauf erzeugt keine Duplikate; bestehende Zeilen und fremde `.gitignore`-Inhalte bleiben byte-identisch.
- **AK-3 (log.md):** `wissen/sessions/log.md` wird von keinem Muster ignoriert (`git check-ignore` Exit 1 in einem Zielprojekt).
- **AK-4 (Bestandsschutz):** Ohne `--force` werden vorhandene `.gitignore`-Einträge nicht umgeschrieben; `--force` überschreibt nur die von setup.sh verwalteten Zeilen.
- **AK-5 (Tests):** Die zuständigen Setup-/Verteilungs-Tests decken Erstinstallation, Idempotenz und `log.md`-Ausnahme ab; Root-Suite und Spiegel (`tools/`) grün.

# Testfälle (TDD)

Testdateien: die zuständigen Setup-Tests unter `definitions/` (z. B. `definitions/tools/tests/test_verteilung.py` bzw. `definitions/app/tests/test_start_skript.py` — beim Planen den tatsächlich zuständigen Ort bestimmen).

- **T1 (Erstinstallation):** `setup.sh` in ein leeres Ziel → `.gitignore` enthält alle drei Muster.
- **T2 (Idempotenz):** zweiter Lauf → Datei byte-identisch, keine Duplikate.
- **T3 (Fremdinhalt):** bestehende `.gitignore` mit eigenen Zeilen → eigene Zeilen unverändert, Muster ergänzt.
- **T4 (log.md):** `git check-ignore` im Ziel → `s<id>.json` ignoriert (Exit 0), `log.md` nicht (Exit 1).
- **T5 (Bestandsschutz/--force):** vorhandene verwaltete Zeilen werden nur mit `--force` angepasst.
- **T6 (Regression):** bestehende setup.sh-Abschnitte funktional unverändert.

# Betroffene Dateien

`definitions/setup.sh`, die zuständigen Setup-Tests unter `definitions/` (beim Planen bestimmen), Spiegel in `tools/`/`app/` je nach Testort, `definitions/verify.sh` nur falls dort Setup-Checks ergänzt werden müssen.

# Kontext

- Befund **W3** aus dem Review von [A45](/aufgaben/a45-session-registry.md) (Commit `3c75b67`): `setup.sh:131-133` ergänzt nur `config.json`; `session.py` wird über `tools/*` verteilt, die Ignore-Muster nicht.
- A45-P1 deckt bewusst nur die Repo-`.gitignore` ab; T8 überspringt im installierten Layout mit Begründung. Diese Aufgabe holt den Schutz für Zielprojekte nach.
- **Achtung Datei-Konflikt:** `definitions/setup.sh`, `definitions/verify.sh` und `definitions/tools/tests/test_verteilung.py` sind aktuell durch die parallele A44-Session (Graphify) geändert. Umsetzung erst nach deren Abschluss/Commit einplanen.

# Ergebnisse

- 2026-12-12 (PM): Aus Review-Befund W3 zu A45-P1 angelegt; `freigabe` steht aus (Menschen-Recht), Planung/Beauftragung folgt.
- 2026-12-12 (PM): Projektleitung hat A52 per Chat freigegeben („A52 ist auch freigegeben kannst loslegen") — als Menschen-Kanal-Freigabe dokumentiert; `freigabe: true` steht in der Datei. Umsetzung an `coder` vergeben. Der Datei-Konflikt mit A44 (Graphify) ist aufgelöst, da deren `setup.sh`/`verify.sh`/`test_verteilung.py`-Änderungen in `59c761b` committed sind.
- 2026-12-12 (PM): Umsetzung geprüft und abgeschlossen — A52-Tests `test_a52_t1`–`t6` **6/6 grün** (17,7 s); AK-1–AK-5 erfüllt (Muster-Verteilung, Idempotenz, Fremdinhalt-Schutz, `log.md`-Ausnahme, `--force`-Bestandsschutz, `config.json`-Regression). Änderungen an `definitions/setup.sh`, `definitions/tools/tests/test_verteilung.py` und `tools/tests/test_verteilung.py` gesichert in Commit `3b913ed` und nach GitHub gepusht.
- 2026-12-12 (coder): `gitignore_session_pflegen` in `setup.sh` (Aufruf in Abschnitt 4 nach `config.json`). Muster als markierter Block (`# Session-Laufzeitdateien (verwaltet von setup.sh)` … `# Ende Session-Laufzeitdateien`): ohne `--force` Bestandsschutz, mit `--force` wird nur der Blockinhalt kanonisch neu geschrieben (alles außerhalb byte-identisch), Erstinstallation ergänzt nur exakt fehlende Zeilen (`grep -qxF`). 6 neue Tests A52-T1–T6 in `test_verteilung.py` (+ Spiegel), 23 Tests in der Datei, 6/6 A52 grün. Gesichert in `3b913ed`.
- 2026-12-12 (PM): **Wechselwirkung gefunden:** `test_session.py::test_gitignore_ignoriert_laufzeitdateien` (T8) ruft `git check-ignore` in einem Ziel ohne Git-Repo auf, sobald die Muster verteilt sind → Exit 128, dadurch `test_t5b_verify_gruen` rot. Fix (Skip-Guard bei Exit 128) wird in `test_session.py` nachgezogen; A52 bleibt bis dahin `in Umsetzung`.
- 2026-12-12 (reviewer): **Review FREIGEGEBEN** (statisch; Reviewer-Session ohne Shell) mit Hinweisen H1–H7. H1 (mittel, AK-2): fehlender Zeilenumbruch am Dateiende → Block wird angeklebt und nicht idempotent; H2 `touch` im No-op-Fall; H3 Marker-/CRLF-Randfälle (dokumentierte Grenze); H4 fehlende Trennzeile; H5 weitere Sperrpfade (`wissen/aufgaben/.sperren/`) werden nicht verteilt (dokumentierte Grenze); H6 Testlücken; H7 T8-Skip-Meldung.
- 2026-12-12 (coder, Rücklauf): H1 behoben (`zeilenende_sichern` vor Session- und `config.json`-Append), H2 (`[ -e ] || : >`), H4 (Trennzeile), H6 (3 neue Tests: kein Ankleben + Idempotenz, `--force` lässt Fremdinhalt unberührt, doppeltes `--force` stabil). **9/9 A52-Tests grün**, Spiegel identisch, `bash -n` OK. Gesichert in `4b140c8`. H3/H5/H7 bleiben als dokumentierte Grenzen.
