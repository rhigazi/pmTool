---
type: Task
title: "A43: QMD-Wissenssuche-Integration abschließen"
description: QMD als schnelle Wissenssuche über wissen/ fertig einrichten und end-to-end validieren, damit die KI gezielt sucht statt das ganze Bundle zu lesen.
task_status: in Umsetzung
phase: 4 Umsetzung
priority: hoch
assigned_to: coder
owner: ai
aktuell: "PM: End-to-End-Validierung der Suche läuft"
---

# Ziel

Die Wissensdatenbank `wissen/` soll für die KI nicht mehr pauschal gelesen werden, sondern über **QMD** gezielt durchsuchbar sein: erst suchen (BM25/hybrid), dann nur die Treffer lesen. Das spart Token und Zeit. Wrapper (`tools/qmd_wissen.py`), Setup (`tools/qmd_setup.sh`), Skill (`qmd-wissenssuche`) und Tests sind bereits angelegt; diese Aufgabe schließt die Integration ab: QMD einrichten, Index bauen, Suche end-to-end belegen, Verteilung/Verify prüfen, dokumentieren, committen.

Freigabe: Die direkte Arbeitsanweisung der Projektleitung (2026-12-12, „die Integration fertigstellen") gilt als Menschen-Kanal-Freigabe dieser Aufgabe (Präzedenz 2026-11-15); das Frontmatter-Feld `freigabe` bleibt der App vorbehalten.

# Akzeptanzkriterien

- **AK-1:** QMD-CLI ist eingerichtet (global, projektlokal oder `npx`-Fallback) und der Wrapper findet sie (`python3 tools/qmd_wissen.py info`).
- **AK-2:** Der projektlokale Index `.qmd/` ist aus `wissen/` gebaut; Embeddings sind erzeugt oder die Nicht-Erzeugung ist begründet dokumentiert.
- **AK-3:** Mindestens die Befehle `suche` (BM25), `frage` (hybrid), `hole` und `mehr` liefern gegen den echten Index nachvollziehbare Treffer (Beispielabfragen im Ergebnisprotokoll).
- **AK-4:** Die Suche liegt unter einem Token-Budget: eine typische Frage („Welche Entscheidung gilt zur Wellen-Freigabe?") beantworten `suche`/`frage` + gezieltes Lesen der Treffer, ohne das Bundle komplett zu lesen.
- **AK-5:** `bash definitions/setup.sh <ziel>` verteilt Wrapper, Setup, Skill und QMD-Konfiguration idempotent; `bash definitions/verify.sh .` endet mit Exit 0 und meldet den QMD-Abschnitt korrekt.
- **AK-6:** Alle QMD-Tests grün (13), Root-Suite grün, keine doppelten Test-Basisnamen (Spiegel-Regel A26).
- **AK-7:** `AGENTS.md`, Skill und Doku beschreiben konsistent „erst suchen, dann lesen" inkl. Index-Pflege nach Änderungen an `wissen/`.
- **AK-8:** Stand ist committed und nach GitHub gepusht.

# Testfälle (TDD)

- **T1:** `python3 tools/qmd_wissen.py init` in tmp-Projekt → `.qmd/index.yml` existiert, enthält Collection `wissen` und die Kontext-Präfixe; `.gitignore` ergänzt (bestehender Test).
- **T2:** `suche`/`frage`/`hole`/`mehr` reichen Modus und Optionen korrekt an QMD weiter (Fake-QMD-Protokoll; bestehende Tests).
- **T3:** Ohne QMD → `setup` schreibt trotzdem die Konfiguration, `suche` endet mit Exit 2 und nennt den `rg`-Fallback (bestehende Tests).
- **T4 (neu, end-to-end):** Gegen den echten Index liefert `suche "Wellen Freigabe"` mindestens einen Treffer unter `wissen/`; der Treffer-Pfad wird mit `hole` gelesen und enthält den gesuchten Begriff.
- **T5 (neu):** `python3 tools/qmd_wissen.py update` nach einer neuen Datei in `wissen/` macht sie auffindbar; ohne Update bleibt sie außerhalb des Index (Nachweis der Pflege-Regel).

# Kontext

- Vorgabe der Projektleitung: weniger Token, präzisere Ziele für die KI durch Wissenssuche statt Volltext-Lesen des Bundles.
- QMD: <https://github.com/tobi/qmd> (`@tobilu/qmd`, Node >= 22). Konfiguration `.qmd/index.yml` wird von `tools/qmd_wissen.py` generiert und ist gitignored.
- Aktueller Stand: Wrapper/Setup/Skill/Tests vorhanden (13 Tests grün); QMD-CLI `/tools/node/bin/qmd` (Node v22) installiert, `.qmd/index.yml` und `.qmd/index.sqlite` aus `wissen/` gebaut (65 Dateien, Embeddings werden nachgezogen). `suche` und `hole` liefern Treffer gegen den echten Index.
- Skill `qmd-wissenssuche`: Erst suchen (`suche` exakt, `frage` konzeptionell mit `intent:`/`lex:`/`vec:`/`hyde:`), dann nur Treffer mit `hole`/`mehr` lesen; Fallback `rg -n`.

# Betroffene Dateien

`tools/qmd_wissen.py`, `tools/qmd_setup.sh`, `tools/tests/test_qmd_wissen.py`, `definitions/tools/qmd_wissen.py`, `definitions/tools/qmd_setup.sh`, `definitions/tools/tests/test_qmd_wissen.py`, `definitions/skills/qmd-wissenssuche/SKILL.md`, `.opencode/skills/qmd-wissenssuche/SKILL.md`, `definitions/setup.sh`, `definitions/verify.sh`, `AGENTS.md`, `definitions/AGENTS.md`, `.gitignore`, `wissen/features.md`, `wissen/log.md`, `wissen/entscheidungen/log.md`, `README.md`

# Ergebnisse

- 2026-12-12 (PM): Aufgabe angenommen (A43) und angelegt; Umsetzung/Validierung läuft.
- 2026-12-12 (PM): QMD installiert (`/tools/node/bin/qmd`), Index über `wissen/` gebaut (63→65 Dokumente), `.qmd/index.yml` erzeugt. 8 Wissensdateien mit ungültigem YAML-Frontmatter repariert (waren aus QMDs gefilterter Suche ausgeschlossen). README + `docs/colab-start.md` dokumentiert (documenter).
- 2026-12-12 (coder, `opencode/subq-savant-1.4-free` nach Modellwechsel): `finde_projekt` fällt bei explizitem `--projekt` nicht mehr auf `cwd` zurück; `qmd_setup.sh` warnt und legt nichts an, wenn `wissen/index.md` fehlt. 2 neue Tests → **15/15 QMD-Tests grün**, Spiegel byte-identisch. Vorheriger coder-Lauf auf Wunsch der Projektleitung unterbrochen und neu gestartet.
- 2026-12-12 (PM): QMD-CLI in der Umgebung gefunden (`/tools/node/bin/qmd`, Node v22.23.5), projektlokale Konfiguration und Index gebaut (`qmd update`: 65 Dateien). End-to-End geprüft: `suche "Wellen Freigabe"` liefert u. a. `wissen/aufgaben/a29-wellen-abarbeiten.md`; `hole "#565366" --von 15 --zeilen 15` zeigt die Freigabe-Regeln. Embeddings werden per `aktualisieren` nachgezogen (50 Hashes offen; Embed-Prozess lief noch).
- 2026-12-12 (PM): Tests `test_qmd_wissen.py` + `test_verteilung.py` grün (26 passed, inkl. Drift-Prüfung Quelle/Spiegel und `verify.sh` auf dem Dev-Repo). Verteilung/Verify-Suite (`test_setup_verteilung.py`, `test_verify_fallback.py`) läuft.
