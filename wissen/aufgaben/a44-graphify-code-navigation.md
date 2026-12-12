---
type: Task
title: "A44: Graphify-Code-Navigation im PM-Tool"
description: Graphify als Code-Knowledge-Graph beim Projekt-Setup installieren und den zugehörigen Skill in die AI-Verarbeitung einbinden, damit die KI gezielter im Programmiercode navigiert statt breit zu suchen.
task_status: offen
phase: 2 Planung
priority: hoch
assigned_to: coder
owner: ai
aktuell: "PM: Aufgabe angelegt, Planung läuft"
---

# Ziel

Das PM-Tool soll [Graphify](https://github.com/Graphify-Labs/graphify) nutzen: ein lokaler, deterministischer Code-Knowledge-Graph (tree-sitter-AST, keine LLM-Credits für Code), den die KI gezielt abfragen kann (`graphify query`, `path`, `explain`, `def`, `callers`, `importers`, `outline` …), statt den Code breit zu durchsuchen oder viele Dateien zu lesen. Die Installation erfolgt beim Setup/Neustart eines Projekts; der mitgelieferte Graphify-Skill wird in die AI-Verarbeitung (AGENTS.md/OpenCode-Skills) aufgenommen.

# Akzeptanzkriterien

- **AK-1:** `definitions/setup.sh` installiert Graphify idempotent beim Projekt-Setup (bevorzugt `uv tool install graphifyy`, Fallback `pipx`; ohne Installationsweg klarer Hinweis statt Abbruch) und registriert den Skill projektlokal (`graphify install --project` bzw. Plattform-äquivalent) so, dass OpenCode ihn lädt.
- **AK-2:** `definitions/verify.sh` prüft Graphify-CLI und Skill-Vorhandensein und meldet den Status konsistent zu den bestehenden optionalen Tools (Moli, QMD).
- **AK-3:** Für das PMTool-Repo ist ein Code-Graph gebaut (`graphify extract . --code-only`), `graphify-out/` liegt vor; die `.gitignore`-Regel (Graph committen oder ignorieren) ist entschieden und begründet.
- **AK-4:** In `AGENTS.md` und `definitions/AGENTS.md` steht die verbindliche Navigations-Regel: Bei Code-Fragen zuerst Graphify (`query`/`path`/`explain`/`def`/`callers`/`outline`), dann gezieltes Lesen; QMD bleibt für `wissen/` zuständig, `rg` ist Fallback. Die Abgrenzung Code (Graphify) vs. Wissen (QMD) ist eindeutig.
- **AK-5:** Ein dokumentierter Weg zum (Re-)Bauen/Aktualisieren des Graphen existiert (z. B. `tools/graphify_setup.sh` oder Erweiterung von `start.sh`/Setup), inklusive Update nach Code-Änderungen.
- **AK-6:** Tests für die Setup-/Verify-Erweiterung sind grün (analog QMD), die Root-Suite ist grün und es gibt keine doppelten Test-Basisnamen (Spiegel-Regel A26).
- **AK-7:** `README.md`/`docs/` beschreiben Installation, Graph-Build, Nutzung und Fallback.
- **AK-8:** Stand ist committed und nach GitHub gepusht.

# Testfälle (TDD)

- **T1:** `setup.sh` in tmp-Projekt mit Fake-`uv` → Graphify wird installiert/registriert, Skill-Datei vorhanden; zweiter Lauf ändert nichts (idempotent).
- **T2:** Ohne `uv`/`pipx` und ohne Graphify → Setup endet erfolgreich mit Hinweis, `verify.sh` meldet den fehlenden Graphify-Abschnitt korrekt.
- **T3:** `graphify extract . --code-only` auf einem kleinen Fixture-Repo erzeugt `graph.json` mit erwarteten Knoten (z. B. Function-Node) und ohne Netzwerkzugriff.
- **T4:** AGENTS-Regel-Nachweis: Regeltext enthält Graphify-vor-Suche-Anweisung und die QMD-Abgrenzung; Verteilung nach `definitions/` ist hash-identisch (Spiegel).
- **T5:** Update-Weg: nach Code-Änderung im Fixture aktualisiert `--update` den Graphen inkrementell.

# Kontext

- Auftrag der Projektleitung (2026-12-12): Graphify für gezieltere Code-Navigation der KI einsetzen, beim Projekt-Setup installieren und den Skill in der AI-Verarbeitung berücksichtigen. „Beim Nordstaat eines Projekts" ist als Setup/Neustart eines Projekts interpretiert.
- Graphify: <https://github.com/Graphify-Labs/graphify> · Docs <https://docs.graphify.com> · PyPI-Paket `graphifyy` (doppeltes y), CLI `graphify`; Voraussetzung Python 3.11.5–3.14 plus `uv` (empfohlen) oder `pipx`.
- Code-Parsing läuft vollständig lokal (tree-sitter); für Code-only sind keine API-Keys nötig. Docs/PDFs würden eine semantische Pass mit Backend benötigen – für diese Aufgabe nicht erforderlich.
- OpenCode zählt bei Graphify zu den Instruction-file-Plattformen; der projektlokale Install schreibt Skill-Dateien z. B. nach `.agents/skills/graphify/` oder `.opencode/skills/graphify/` – der Planner klärt den exakten Pfad.
- Abgrenzung zu A43 (QMD-Wissenssuche): QMD durchsucht `wissen/`, Graphify erschließt Programmiercode. Beide ergänzen sich; keine gegenseitige Verdrängung.

# Betroffene Dateien

`definitions/setup.sh`, `definitions/verify.sh`, `AGENTS.md`, `definitions/AGENTS.md`, `definitions/skills/` (Graphify-Skill-Snapshot), `.opencode/skills/`, `tools/graphify_setup.sh` (neu), `start.sh`, `.gitignore`, `README.md`, `docs/colab-start.md`, `wissen/features.md`, `wissen/log.md`, `wissen/entscheidungen/log.md`

# Ergebnisse

- 2026-12-12 (PM): Aufgabe von der Projektleitung beauftragt, angenommen als A44 und angelegt; Planung folgt.
