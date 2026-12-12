---
type: Feature
title: Wissenssuche (QMD)
description: Gezielte Suche in der OKF-Wissensdatenbank über QMD (BM25, hybrid, Reranking) mit rg-Fallback — erst suchen, dann nur die Treffer lesen.
tags: [features, wissenssuche, qmd, werkzeug]
status: in Umsetzung
priority: hoch
---

# Ziel

Die KI liest `wissen/` nicht mehr pauschal, sondern sucht gezielt und liest nur die Treffer: weniger Token, präzisere Antworten, schnellere Orientierung bei Aufgaben, Entscheidungen, Features, User Stories und Wellen.

# Umsetzung

- **Wrapper:** `tools/qmd_wissen.py` (Quelle `definitions/tools/qmd_wissen.py`) kapselt die QMD-CLI: `suche` (BM25), `frage` (hybrid + Reranking), `hole`/`mehr` (Treffer lesen), `update`/`aktualisieren` (Index pflegen), `status`/`info`/`doctor`.
- **Setup:** `tools/qmd_setup.sh` installiert QMD best effort (npm/bun/global/projektlokal/`npx`-Fallback) und baut den Index; `definitions/setup.sh` ruft es in Abschnitt 11 auf (`--no-qmd`/`QMD_SKIP`).
- **Skill:** `qmd-wissenssuche` (`.opencode/skills/`) beschreibt den Ablauf „erst suchen, dann gezielt lesen" inkl. Query-Handwerk (`intent:`/`lex:`/`vec:`/`hyde:`).
- **Index:** projektlokal unter `.qmd/` (gitignored), abgeleitet aus `wissen/`; nach Änderungen `update` bzw. `aktualisieren`.
- **Fallback:** ohne QMD `rg -n "<begriff>" wissen/`; `verify.sh` meldet den QMD-Status nur als Hinweis (kein Pflicht-Gate).

# Akzeptanzkriterien

- Einrichtung über `setup.sh` idempotent; ohne Node/Netz bleibt das Setup erfolgreich (Fallback).
- `suche`/`frage`/`hole`/`mehr` funktionieren gegen den echten Index.
- Ein explizites `--projekt` ohne `wissen/` darf niemals stillschweigend ein anderes Projekt indexieren.

# Zugehörige Aufgaben

- [A43: QMD-Wissenssuche-Integration abschließen](/aufgaben/a43-qmd-wissenssuche-integration.md)
