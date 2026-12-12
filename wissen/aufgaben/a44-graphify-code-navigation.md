---
type: Task
title: "A44: Graphify-Code-Navigation im PM-Tool"
description: Graphify als Code-Knowledge-Graph beim Projekt-Setup installieren und den zugehörigen Skill in die AI-Verarbeitung einbinden, damit die KI gezielter im Programmiercode navigiert statt breit zu suchen.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: hoch
assigned_to: coder
owner: ai
aktuell: ""
freigabe: true
---

# Ziel

Das PM-Tool nutzt [Graphify](https://github.com/Graphify-Labs/graphify): ein lokaler, deterministischer Code-Knowledge-Graph (tree-sitter-AST, keine LLM-Credits für Code), den die KI gezielt abfragt (`graphify query`, `path`, `explain`, `def`, `callers`, `importers`, `outline` …), statt den Code breit zu durchsuchen oder viele Dateien zu lesen. Die CLI wird beim Projekt-Setup/Neustart installiert, der Graph projektlokal gebaut und aktuell gehalten, der Graphify-Skill liegt projektlokal in `.opencode/skills/` und die verbindliche Navigations-Regel steht in `AGENTS.md`/`definitions/AGENTS.md`.

**Abgrenzung (verbindlich):** Graphify = Programmiercode · QMD (A43) = `wissen/` · `rg` = Fallback, wenn Graph oder CLI fehlen.

# Klärungen (Technik, verbindlich für die Umsetzung)

- **E1 – Skill per Snapshot, kein `graphify install` im Ziel.** Verifiziert an `graphify 0.9.129`: `graphify install --project --platform opencode` schreibt drei Dinge — `.opencode/skills/graphify/` (`SKILL.md`, `references/*.md`, `.graphify_version`), einen englischen `## graphify`-Block **in `AGENTS.md`** und `.opencode/plugins/graphify.js` (Hook, der Shell-Befehle prefixet). Der Installer-Lauf im Ziel würde `AGENTS.md` verändern (Drift zu `definitions/AGENTS.md`, `setup.sh --force` überschreibt den Block wieder) und eine zweite, fremdsprachige Regelquelle neben unserer Regel anlegen. Deshalb: Skill-Inhalt als Snapshot unter `definitions/skills/graphify/` (Single Source of Truth, wie `qmd-wissenssuche`/`duckdb-docs`) und Verteilung über den bestehenden Abschnitt `4c) Projekt-Skills`. Kein OpenCode-Plugin: Hook-Verhalten ist versionsabhängig (OpenCode 1 `server()` / 2 `setup()`) und für die Regel nicht erforderlich.
- **E2 – `graphify-out/` wird gitignored.** Messung im Repo (Kopie): 84 Code-Dateien, 2832 Knoten, 6888 Kanten, Bau ~34 s, `graphify-out/` = **7,6 MB** (`graph.json` 2,9 MB + `cache/` 4,3 MB). `graph.json` wird bei jedem Build komplett neu geschrieben → hoher Diff-Lärm, wachsende Historie. Analog zu `.qmd/`: generiert, projektlokal, beim Setup/Start neu gebaut. Fallback ohne Graph: `rg`.
- **E3 – Aktualisierung ohne Git-Hooks.** Kein `graphify hook install` (schreibt `.git/hooks` + registriert einen Merge-Driver; Nebenwirkungen auf jedes `commit`/`checkout`, nicht versioniert). Stattdessen: `graphify update .` (AST-only, inkrementell, gemessen ~5 s) über `tools/graphify_setup.sh --update`, aufgerufen in `start.sh` (Schritt 6b) und als Pflicht in der AGENTS-Regel nach Code-Änderungen.
- **E4 – Deterministischer Build.** Nur bauen, wenn `graphify-out/graph.json` fehlt (Idempotenz, kein Rebuild bei jedem Setup); immer `--code-only` und `GRAPHIFY_BACKEND=none` (keine Backend-Autodetection, keine API-Keys, keine LLM-Tipps); `timeout 300`; best effort (Exit 0, Warnung statt Abbruch).
- **E5 – CLI-Fund.** `uv tool install graphifyy` legt die Binaries nach `~/.local/bin` — im Container **nicht** im `PATH` (verifiziert). Suche daher in dieser Reihenfolge: `GRAPHIFY_BIN` → `command -v graphify` → `~/.local/bin/graphify` → `~/.local/share/uv/tools/graphifyy/bin/graphify` → `~/.local/pipx/venvs/graphifyy/bin/graphify`. Installationsweg: `uv tool install graphifyy` (uv ist im Container vorhanden), Fallback `pipx install graphifyy`, sonst Hinweis.
- **E6 – Test-Isolation.** `tools/graphify_setup.sh` überspringt Install+Build, wenn `GRAPHIFY_SKIP=1` oder `PYTEST_CURRENT_TEST` gesetzt ist (Muster `qmd_setup.sh`) — sonst würden die bestehenden Setup-/Start-Tests echte Graphen bauen (langsam, nicht idempotent). Neue Tests rufen das Skript direkt mit `GRAPHIFY_BIN=<fake>` und ohne `PYTEST_CURRENT_TEST` auf; Fakes protokollieren Aufrufe und Env (kein Netz, keine echte Installation).
- **E7 – Kein Versions-Pin.** Installation wie bei QMD ohne Pin; `verify.sh` zeigt `graphify --version`, `.graphify_version` im Snapshot dokumentiert die Herkunft (0.9.129). Nur das offizielle Paket `graphifyy` (doppeltes y) verwenden — andere `graphify*`-Pakete sind nicht affiliiert.
- **E8 – Mehrdeutige Symbole.** Das Repo führt `definitions/tools/` und den Spiegel `tools/` → gleiche Symbole doppelt (`graphify callers _laeuft` → 4 Treffer). Die Regel nennt deshalb die Präzisierung `FILE:NAME` (z. B. `graphify def tools/tests/test_verteilung.py:_laeuft`); kein `--exclude`, weil beide Bäume real genutzt werden.

# Akzeptanzkriterien

- **AK-1:** `definitions/setup.sh` verteilt den Graphify-Skill idempotent nach `.opencode/skills/graphify/` (Quelle `definitions/skills/graphify/`, hash-identisch, inkl. `references/` und `.graphify_version`) und installiert die CLI best effort (`uv tool install graphifyy`, Fallback `pipx`, sonst klarer Hinweis). Ohne Installationsweg endet das Setup erfolgreich (Exit 0).
- **AK-2:** `definitions/setup.sh` baut den Graph über `tools/graphify_setup.sh` (Abschnitt „12) Code-Graph (Graphify)") nur, wenn `graphify-out/graph.json` fehlt; `--code-only`, `GRAPHIFY_BACKEND=none`, Timeout, best effort. `--no-graphify` bzw. `GRAPHIFY_SKIP=1` überspringt; `--update` aktualisiert inkrementell.
- **AK-3:** `definitions/verify.sh` prüft in einem neuen Abschnitt „9) Code-Graph (Graphify, optional)" CLI, `graphify-out/graph.json` und Skill und meldet nur `✓`/`!` — **nie** `✗`; der Exit-Code der übrigen Abschnitte bleibt unverändert.
- **AK-4:** In `AGENTS.md` **und** `definitions/AGENTS.md` steht dieselbe verbindliche Regel: bei Code-Fragen zuerst Graphify (nur wenn `graphify-out/graph.json` existiert) — `query`/`path`/`explain`/`def`/`callers`/`importers`/`outline`, Präzisierung `FILE:NAME`; `graphify update .` nach Code-Änderungen; QMD bleibt für `wissen/`, `rg` ist Fallback.
- **AK-5:** Für das PMTool-Repo ist der Graph gebaut (`graphify-out/graph.json`), `graphify-out/` ist gitignored und `git check-ignore graphify-out/graph.json` belegt das (E2).
- **AK-6:** Der Update-Weg ist dokumentiert und verdrahtet: `bash tools/graphify_setup.sh . --update`, Aufruf in `start.sh` (Schritt 6b, mit `--dry-run`-/`PYTEST_CURRENT_TEST`-/`GRAPHIFY_SKIP`-Schutz).
- **AK-7:** Tests für Setup/Verify/Regel/Doku sind grün, die Root-Suite ist grün, keine doppelten Test-Basisnamen (Spiegel-Regel A26), keine Cache-Artefakte verteilt.
- **AK-8:** `README.md` und `definitions/README.md` beschreiben Installation, Graph-Build, Nutzung, Abgrenzung zu QMD und den `rg`-Fallback.
- **AK-9:** Stand ist committed und nach GitHub gepusht.

# Testfälle (TDD)

Testdateien (Basisnamen repo-weit eindeutig, A26): **P1** → `definitions/tools/tests/test_graphify_setup.py` (neu) · **P2** → `definitions/tools/tests/test_verteilung.py` (erweitern) · **P3** → `definitions/app/tests/test_agents_regel.py` (neu) · **P4** → `definitions/app/tests/test_verify_graphify.py` (neu) · **P5** → `definitions/app/tests/test_start_skript.py` (erweitern) · **P6** → `definitions/app/tests/test_graphify_doku.py` (neu) · **P7** → End-to-End (CLI-Szenarien, siehe unten).

- **T1 (P1, Skript):** Mit Fake-`graphify` (`GRAPHIFY_BIN`) und fehlendem Graphen ruft `bash tools/graphify_setup.sh <tmp>` genau `extract . --code-only` auf, setzt `GRAPHIFY_BACKEND=none`, endet mit Exit 0 und meldet den gebauten Graphen.
- **T2 (P1, Idempotenz):** Zweiter Lauf bei vorhandenem `graphify-out/graph.json` ruft nichts auf, meldet „vorhanden" und lässt die Datei unverändert; `--update` ruft stattdessen `update .` auf.
- **T3 (P1, Skip):** `GRAPHIFY_SKIP=1` bzw. gesetztes `PYTEST_CURRENT_TEST` → keine Aufrufe, Exit 0, Hinweis „übersprungen".
- **T4 (P1, kein CLI):** Ohne `GRAPHIFY_BIN`, ohne `graphify`/`uv`/`pipx` im `PATH` → Exit 0, Warnung mit `uv tool install graphifyy`, nichts gebaut.
- **T5 (P1, Installation):** Fake-`uv` im `PATH` protokolliert `tool install graphifyy`; danach wird ein Fake-`graphify` unter `$HOME/.local/bin` gefunden und für den Build genutzt. Fehlt `uv`, aber Fake-`pipx` existiert → `pipx install graphifyy`.
- **T6 (P1, Ziel fehlt):** Nicht existierendes Ziel → Exit 2 mit Meldung, keine Aktion.
- **T7 (P1, Setup-Verdrahtung):** `setup.sh <tmp>` zeigt Abschnitt „12) Code-Graph (Graphify)"; `setup.sh --no-graphify` meldet „übersprungen"; `tools/graphify_setup.sh` und `tools/tests/test_graphify_setup.py` liegen verteilt vor; `graphify-out/` wird nie mitverteilt.
- **T8 (P2, Verteilung):** `setup.sh --wissen` in tmp legt `.opencode/skills/graphify/SKILL.md`, `references/query.md` und `.graphify_version` an; zweiter Lauf überschreibt nichts (Idempotenz).
- **T9 (P2, Spiegel):** `definitions/skills/graphify/` und `.opencode/skills/graphify/` sind hash-identisch (Baumvergleich wie `test_verteilung.baum`), `SKILL.md` hat `name: graphify` und eine nicht-leere `description`.
- **T10 (P3, Regel):** Beide `AGENTS.md` enthalten einen Abschnitt „Code-Navigation (Graphify)" mit `graphify query`, `graphify def`, `graphify update`, der Bedingung `graphify-out/graph.json`, dem QMD-Vorrang für `wissen/` und dem `rg`-Fallback; beide Dateien sind byte-identisch (sha256).
- **T11 (P4, Verify grün):** Ziel mit Graph, Fake-CLI und Skill → Abschnitt „9)" zeigt `✓` für CLI, Graph und Skill, Exit 0.
- **T12 (P4, Verify optional):** Ohne CLI/Graph/Skill → Abschnitt „9)" enthält nur `!`-Zeilen und **kein** `✗`; Exit bleibt 0. Fehlt die App, bleibt der Exit 1 (Graphify beeinflusst den Befund nicht).
- **T13 (P5, Start-Update):** Mit `graphify-out/graph.json` und Fake-CLI ruft `start.sh` `update .` auf; `--dry-run`, `GRAPHIFY_SKIP=1` und `PYTEST_CURRENT_TEST` → kein Aufruf; ohne Graph → kein Aufruf, kein Fehler.
- **T14 (P6, Ignore):** `.gitignore` enthält `graphify-out/`; `git check-ignore graphify-out/graph.json` endet mit 0.
- **T15 (P6, Doku):** `README.md` enthält einen Abschnitt „Code-Navigation (Graphify)" mit `uv tool install graphifyy`, `graphify extract . --code-only`, `graphify update .`, `rg`-Fallback und dem gitignored-Hinweis; `definitions/README.md` nennt den Skill `graphify`.
- **T16 (P7, end-to-end):** Im Repo liefert `bash tools/graphify_setup.sh .` einen Graphen; `graphify def <bekanntes Symbol>` findet `file:line`, `graphify outline tools/qmd_setup.sh` listet Symbole, `graphify query "…"` liefert einen Teilgraphen (Exit 0); `bash definitions/verify.sh .` ist Exit 0; Root-Suite grün.

# Arbeitspakete

## P1 – Graph-Werkzeug `tools/graphify_setup.sh` + Setup-Verdrahtung (Priorität: hoch)

**Ziel:** Ein best-effort, idempotentes Skript, das die CLI findet/installiert und den Code-Graphen baut bzw. aktualisiert; `setup.sh` ruft es in einem eigenen Abschnitt auf.

**Tests (rot zuerst):** T1–T7 in `definitions/tools/tests/test_graphify_setup.py`.

**Umsetzung (grün):**
- Neues Skript mit `set -u`, Aufruf `bash tools/graphify_setup.sh [ZIEL] [--update] [--force]`; Env `GRAPHIFY_BIN`, `GRAPHIFY_SKIP`, `GRAPHIFY_VERSION`.
- CLI-Fund in der Reihenfolge aus E5; Installation `uv tool install graphifyy` → `pipx install graphifyy` → Hinweis (kein Abbruch).
- Build: `GRAPHIFY_BACKEND=none <cli> extract . --code-only` im Ziel, `timeout 300`, nur wenn `graphify-out/graph.json` fehlt oder `--update`/`--force` gesetzt ist (`--update` → `update .`).
- `definitions/setup.sh`: Option `--no-graphify` (analog `--no-qmd`), Hilfe-Kommentar ergänzen, Abschnitt „12) Code-Graph (Graphify)" nach QMD; **keine** Zeile mit „übersprungen (Quelle = Ziel)" in diesem Abschnitt (sonst bricht `test_verteilung.test_t9` mit exakt 3 Vorkommen).
- Spiegel `tools/graphify_setup.sh` + Test per `setup.sh --force` erzeugen (Single Source = `definitions/tools/`).

**Betroffene Dateien:** `definitions/tools/graphify_setup.sh` (neu), `definitions/tools/tests/test_graphify_setup.py` (neu), `definitions/setup.sh`, `tools/graphify_setup.sh`, `tools/tests/test_graphify_setup.py` (Spiegel).

## P2 – Skill-Snapshot und Verteilung (Priorität: hoch)

**Ziel:** Der Graphify-Skill liegt als Snapshot in `definitions/skills/graphify/` und wird projektlokal nach `.opencode/skills/graphify/` verteilt — OpenCode lädt ihn als Skill-ID `graphify`.

**Tests (rot zuerst):** T8, T9 (`test_verteilung.py` erweitern).

**Umsetzung (grün):**
- Snapshot erzeugen (beides existiert im Repo noch nicht): in einem Wegwerf-Verzeichnis `graphify install --project --platform opencode` laufen lassen und das entstandene `.opencode/skills/graphify/` **unverändert** nach `definitions/skills/graphify/` übernehmen (`SKILL.md`, `references/` mit 8 Dateien, `.graphify_version` = `0.9.129`); die dabei zusätzlich erzeugten Dateien `AGENTS.md` und `.opencode/plugins/graphify.js` werden **nicht** übernommen (E1). Keine deutschen Zusätze im Snapshot — die Regel steht in `AGENTS.md`.
- Spiegel `.opencode/skills/graphify/` inhaltsgleich halten; Abschnitt `4c` in `setup.sh` verteilt neue Skill-Verzeichnisse automatisch (keine Code-Änderung nötig).
- Prüfen: keine `.gitignore`-/Cache-Dateien im Snapshot.

**Betroffene Dateien:** `definitions/skills/graphify/**` (neu), `.opencode/skills/graphify/**` (Spiegel), `definitions/tools/tests/test_verteilung.py`.

## P3 – Verbindliche Navigations-Regel in `AGENTS.md` (Priorität: hoch)

**Ziel:** Die KI navigiert Code zuerst über Graphify, Wissen über QMD, `rg` als Fallback — als kurze, verbindliche Regel in beiden Regel-Dateien.

**Tests (rot zuerst):** T10 in `definitions/app/tests/test_agents_regel.py`.

**Umsetzung (grün):**
- Neuer Abschnitt „Code-Navigation (Graphify)" in `definitions/AGENTS.md` (Single Source) mit: Bedingung `graphify-out/graph.json` existiert; `graphify query "<frage>"` für breite Fragen, `def`/`callers`/`callees`/`chain`/`importers`/`tests`/`outline` für `file:line`, `path`/`explain` für Zusammenhänge; Präzisierung `FILE:NAME` bei Mehrdeutigkeit (E8); `graphify update .` nach Code-Änderungen; QMD bleibt für `wissen/`; `rg` als Fallback ohne Graph/CLI; kein pauschales Lesen ganzer Bäume.
- Identisch nach `AGENTS.md` spiegeln (byte-gleich).
- Kein Verweis auf das OpenCode-Plugin und kein zweiter englischer Regelblock (E1).

**Betroffene Dateien:** `definitions/AGENTS.md`, `AGENTS.md`, `definitions/app/tests/test_agents_regel.py` (neu).

## P4 – `verify.sh`-Abschnitt (Priorität: mittel)

**Ziel:** Nach einem Neustart ist in einem Befehl sichtbar, ob CLI, Graph und Skill vorhanden sind — ohne das Setup rot zu machen.

**Tests (rot zuerst):** T11, T12 in `definitions/app/tests/test_verify_graphify.py`.

**Umsetzung (grün):** Neuer Abschnitt „9) Code-Graph (Graphify, optional)" (QMD bleibt 8): `ok` bei CLI (`graphify --version`), `graphify-out/graph.json`, `.opencode/skills/graphify/SKILL.md`; sonst `warn` mit Lösungshinweis (`bash tools/graphify_setup.sh <ziel>` / `setup.sh`). Keine `bad`-Aufrufe, keine neuen Pflicht-Einträge in Abschnitt 1.

**Betroffene Dateien:** `definitions/verify.sh`, `definitions/app/tests/test_verify_graphify.py` (neu).

## P5 – Graph-Aktualisierung beim Start (Priorität: mittel)

**Ziel:** Nach einem Neustart/Start ist der Graph aktuell, ohne dass jemand daran denken muss.

**Tests (rot zuerst):** T13 in `definitions/app/tests/test_start_skript.py`.

**Umsetzung (grün):** In `start.sh` Schritt „6b) Code-Graph aktualisieren" vor der App: nur wenn `tools/graphify_setup.sh` und `graphify-out/graph.json` existieren, `MIT_VERIFY`-analoges Verhalten, Abbruch nur als Warnung; übersprungen bei `--dry-run`, `GRAPHIFY_SKIP=1` und gesetztem `PYTEST_CURRENT_TEST`.

**Betroffene Dateien:** `start.sh`, `definitions/app/tests/test_start_skript.py`.

## P6 – `.gitignore` und Dokumentation (Priorität: mittel)

**Ziel:** Der Graph ist bewusst nicht versioniert und der Weg zu Installation/Build/Update/Fallback ist dokumentiert.

**Tests (rot zuerst):** T14, T15 in `definitions/app/tests/test_graphify_doku.py`.

**Umsetzung (grün):** `.gitignore` um `graphify-out/` ergänzen (Kommentar „Code-Graph (generiert, projektlokal)"); `README.md`-Abschnitt „Code-Navigation (Graphify, optional)" nach dem QMD-Abschnitt (Installation, Build, Update, `rg`-Fallback, gitignored, Abgrenzung, Paketname `graphifyy`); `definitions/README.md`-Tabelle um Skill `graphify` und `graphify_setup.sh` ergänzen.

**Betroffene Dateien:** `.gitignore`, `README.md`, `definitions/README.md`, `definitions/app/tests/test_graphify_doku.py` (neu).

## P7 – Graph im Repo bauen, OKF pflegen, committen (Priorität: hoch; letzter Schritt)

**Ziel:** Nachweis am echten Repo und dokumentierter Abschluss.

**Tests (rot zuerst):** T16 (End-to-End; zusätzlich als Tester-Szenarien unten).

**Umsetzung (grün):** `bash tools/graphify_setup.sh .` im Repo; Stichproben (`def`, `outline`, `query`, `callers` mit `FILE:NAME`); `bash definitions/verify.sh .`; Root-Suite; dann `wissen/features.md`, `wissen/log.md`, `wissen/entscheidungen/log.md` (E1–E8 als Entscheidungen) und `# Ergebnisse` fortschreiben; commit + push.

**Betroffene Dateien:** `graphify-out/` (generiert, ignoriert), `wissen/features.md`, `wissen/log.md`, `wissen/entscheidungen/log.md`, `README.md` (falls Nachträge).

# Reihenfolge, Abhängigkeiten & Parallelität

- **Parallel startbar:** P1, P2, P3 und P6 — disjunkte Dateien.
- **Nach P1:** P4 (nutzt dieselbe CLI-Fund-Logik) und P5 (ruft `tools/graphify_setup.sh`).
- **Nach P1 + P6:** P7 (Build + Doku-Nachweis + Commit).
- **Dateikonflikte:** keine. Einzige gemeinsame Berührung ist `definitions/setup.sh` (nur P1) — P2 braucht dort keine Änderung, weil Abschnitt `4c` neue Skill-Verzeichnisse generisch verteilt. Damit sind P1/P2/P3/P6 echt parallel vergebbar.
- **Welle:** Eine Welle ist nicht nötig; die Aufgabe ist mit P1/P2/P3/P6 als erste Runde und P4/P5 als zweite Runde in zwei Runden abgeschlossen.

# Kontext

- Auftrag der Projektleitung (2026-12-12): Graphify für gezieltere Code-Navigation einsetzen, beim Projekt-Setup installieren und den Skill in der AI-Verarbeitung berücksichtigen. „Beim Neustart eines Projekts" ist als Setup/Start eines Projekts interpretiert.
- Graphify: <https://github.com/Graphify-Labs/graphify> · Docs <https://docs.graphify.com> · PyPI-Paket `graphifyy` (doppeltes y), CLI `graphify`. Voraussetzung Python 3.11.5–3.14 plus `uv` (empfohlen) oder `pipx`.
- Lokal verifiziert (2026-12-12, `graphify 0.9.129`, `uv tool install graphifyy`): `extract . --code-only` arbeitet ohne API-Key und ohne Netz; Fixture mit 1 Datei → 3 Knoten, `def`/`outline`/`query` liefern `file:line`; `update .` nach Änderung erweitert den Graphen (2 → 4 Knoten, ~5 s); Repo-Build: 84 Dateien, 2832 Knoten, 6888 Kanten, ~34 s, `graphify-out/` 7,6 MB.
- `graphify install --project --platform opencode` schreibt `.opencode/skills/graphify/`, einen `## graphify`-Block in `AGENTS.md` und `.opencode/plugins/graphify.js` — im Ziel **nicht** ausführen (E1).
- OpenCode-Skill-Ladepfade: `~/.config/opencode/skills`, global-kompatibel `~/.claude/skills`/`~/.agents/skills`, projektlokal `.opencode/skills`, projektkompatibel `.claude/skills`/`.agents/skills`; Präzedenz `.opencode/skills` > `.agents/skills`. Verzeichnis mit `SKILL.md` = ein Skill, ID = Verzeichnisname (`graphify`).
- Abgrenzung zu A43: QMD durchsucht `wissen/`, Graphify erschließt Programmiercode; beide ergänzen sich, keine gegenseitige Verdrängung.
- Kein UI-Anteil: keine Moli-Szenarien nötig. Tester-Szenarien (CLI): **S1** frisches tmp-Projekt + `setup.sh` → Skill vorhanden, Abschnitt 12 gemeldet, Exit 0; **S2** Neustart `verify.sh` → Abschnitt 9 grün, Exit 0; **S3** Code-Frage im Repo → `graphify def`/`query` liefert `file:line`, ohne den Baum zu lesen; **S4** ohne CLI → Setup/Verify bleiben grün mit Hinweis, `rg`-Fallback funktioniert.

# Betroffene Dateien

`definitions/tools/graphify_setup.sh` (neu), `definitions/tools/tests/test_graphify_setup.py` (neu), `definitions/tools/tests/test_verteilung.py`, `definitions/setup.sh`, `definitions/verify.sh`, `definitions/skills/graphify/**` (neu), `.opencode/skills/graphify/**` (Spiegel), `definitions/AGENTS.md`, `AGENTS.md`, `definitions/app/tests/test_agents_regel.py` (neu), `definitions/app/tests/test_verify_graphify.py` (neu), `definitions/app/tests/test_graphify_doku.py` (neu), `definitions/app/tests/test_start_skript.py`, `start.sh`, `.gitignore`, `README.md`, `definitions/README.md`, `wissen/features.md`, `wissen/log.md`, `wissen/entscheidungen/log.md`; Spiegel `tools/graphify_setup.sh`, `tools/tests/test_graphify_setup.py` (per `setup.sh --force`), generiert/ignoriert: `graphify-out/`.

# Ergebnisse

- 2026-12-12 (PM): Aufgabe von der Projektleitung beauftragt, angenommen als A44 und angelegt; Planung folgt.
- 2026-12-12 (planner): Plan überarbeitet — Technik geklärt (E1–E8, lokal gegen `graphify 0.9.129` verifiziert), 7 Arbeitspakete (P1–P7) mit Testfällen je Paket, keine Dateikonflikte; P1/P2/P3/P6 parallel, P4/P5 nach P1, P7 zuletzt.
- 2026-12-12 (PM): Projektleitung hat die Umsetzung per Chat ausdrücklich freigegeben („vollen Zugriff, keine Einzelfreigabe nötig") — als Menschen-Kanal-Freigabe dokumentiert; das Frontmatter-Feld `freigabe` bleibt dem Menschen-Kanal vorbehalten. Umsetzung an `coder` vergeben.
- 2026-12-12 (PM): **P7-Abschluss belegt.** `bash definitions/verify.sh .` → **Exit 0**, Abschnitt „9) Code-Graph (Graphify, optional)" grün (CLI `graphify 0.9.129`, `graphify-out/graph.json`, Skill `graphify`). Graphify-Testdateien (`test_graphify_setup`, `test_agents_regel`, `test_verify_graphify`, `test_start_skript`, `test_graphify_doku`, `test_verteilung`): **94 passed, 1 failed** — der einzige Fehlschlag war `test_verteilung::test_t7` durch ein vom Testlauf erzeugtes `.pytest_cache` in `definitions/tools/tests/` (kein Code-Drift; nach Cache-Bereinigung **1 passed**). Graph im Repo gebaut und gitignored (`git check-ignore` belegt). Entscheidungen E1–E8 im [Entscheidungslog](/entscheidungen/log.md), Feature-Stand in [features.md](/features.md) und [log.md](/log.md). Stand committed und gepusht. **Abgenommen durch die Projektleitung am 2026-12-12** („Ist hiermit abgenommen").
