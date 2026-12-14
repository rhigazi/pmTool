---
type: Task
title: "A59: Refactoring & Modularisierung der AGENTS.md"
description: "Root-AGENTS.md schlank und handlungsorientiert machen (max. 100–150 Zeilen), domänenspezifische Regeln in Unterverzeichnis-AGENTS.md verschieben und tiefe Workflows per Progressive Disclosure nach docs/agents/ auslagern — ohne Verlust kritischer Befehle, Sicherheitsgrenzen und Stolperfallen."
task_status: offen
phase: 2 Planung
priority: normal
assigned_to: planner
feature: /features/okf-projekt-manager-spa.md
owner: ai
aktuell: "planner: Inventur + Klassifikationstabelle (Q1/Q2 entschieden 2026-12-14) – Freigabe der Projektleitung steht aus"
---

# Ziel

Die bestehende `AGENTS.md` im Repository wird nach den Prinzipien **Progressive Disclosure** und **Scope-Trennung** umstrukturiert. Ergebnis ist eine schlanke, hochwirksame Root-`AGENTS.md` (max. 100–150 Zeilen), ergänzt durch fokussierte Unterverzeichnis-Dateien und ausgelagerte Referenzdokumente. Kritische Regeln bleiben vollständig erhalten; Ballast fällt weg.

# 1. Verbindliche Leitlinien

1. **Kein Informationsverlust bei kritischen Regeln:**
   - Exakte Build-, Test-, Lint- und Typecheck-Befehle (inkl. wichtiger Flags), Sicherheitsgrenzen (`Never` / `Ask first`), nicht-offensichtliche Stolperfallen und projektspezifische Konventionen müssen erhalten bleiben.
2. **Konsequentes Kürzen von Ballast:**
   - Entferne generische Best Practices, die ein Coding-Agent ohnehin beherrscht (z. B. „schreibe sauberen Code", „nutze sprechende Namen").
   - Entferne veraltete Workarounds oder Regeln, die bereits durch Linter, Formatter oder Typechecks erzwungen werden.
   - Entferne lange statische Verzeichnisbäume oder Prosa-Erklärungen ohne direkten Handlungsbezug.
3. **Hierarchische Aufteilung (Scope-Prinzip):**
   - **Root-`AGENTS.md`:** Behält nur repo-weite Fakten, globale Befehle, Git-/PR-Regeln, übergreifende Leitplanken und Verweise.
   - **Subdirectory-`AGENTS.md`:** Verschiebe domain- oder service-spezifische Regeln (z. B. für `frontend/`, `backend/`, `infra/`, `packages/*`) in eigene `AGENTS.md`-Dateien im jeweiligen Verzeichnis, sofern diese Verzeichnisse existieren und eigene Regeln haben. Wiederhole dort keine Root-Regeln.
4. **Progressive Disclosure für tiefe Workflows:**
   - Lagere mehrstufige SOPs, Migrationsanleitungen, Release-Checklisten oder ausführliche Code-Beispiele in gezielte Dateien unter `docs/agents/` (oder bestehende `docs/`-Strukturen) aus.
   - Ersetze ausgelagerte Blöcke in der `AGENTS.md` durch einen einzeiligen Trigger-Verweis nach dem Muster:
     `- Bei <konkreter Aufgabe/Trigger>: lies zuerst \`docs/agents/<datei>.md\`.`
5. **Format & Stil:**
   - Schreibe imperativ, präzise und token-effizient (Listen und kurze Code-Snippets statt langer Absätze).
   - Nutze klare Überschriften: `Stack & Commands`, `Architecture & Entry Points`, `Conventions`, `Boundaries`, `Task References`.

# 2. Arbeitsablauf

1. **Bestandsaufnahme:**
   - Lies die aktuelle `AGENTS.md` sowie `package.json` / `Makefile` / `pyproject.toml` (o. Ä.) und prüfe die Verzeichnisstruktur, um zu verifizieren, welche Befehle und Pfade aktuell existieren.
2. **Klassifizierung aller Abschnitte:**
   - Ordne jeden Abschnitt der bestehenden `AGENTS.md` einer Kategorie zu:
     - `KEEP_ROOT` (repo-weit, knapp, handlungsrelevant)
     - `MOVE_SUBDIR` (gehört in `<pfad>/AGENTS.md`)
     - `EXTRACT_DOC` (tiefer Workflow → `docs/agents/<thema>.md`)
     - `DELETE` (generisch, redundant zu Lintern oder veraltet)
3. **Prüf-Stopp vor dem Schreiben (falls destruktiv/umfangreich):**
   - Zeige zunächst eine kompakte Übersicht der geplanten Dateistruktur sowie eine Liste der Inhalte, die unter `DELETE` entfernt werden sollen.
   - Setze die Änderungen erst nach Bestätigung um (oder direkt, falls explizit ohne Rückfrage beauftragt).
4. **Umsetzung & Verifikation:**
   - Erstelle/aktualisiere alle betroffenen `AGENTS.md`- und `docs/agents/*.md`-Dateien.
   - Prüfe abschließend:
     - Hat die Root-`AGENTS.md` maximal 150 Zeilen?
     - Funktionieren alle referenzierten Dateipfade und CLI-Befehle?
     - Gibt es keine widersprüchlichen oder doppelten Regeln zwischen Root- und Unterverzeichnis-Dateien?

# Bestandsaufnahme (2026-12-14, PM)

- Root-`AGENTS.md`: **105 Zeilen** (Limit 100–150 damit bereits eingehalten); die eigentliche Arbeit ist Scope-Trennung und Progressive Disclosure, nicht Zeilenkürzung um jeden Preis.
- **Spiegel:** `definitions/AGENTS.md` ist aktuell **byte-identisch** zur Root-Datei; `definitions/setup.sh` verteilt sie per `install_file "$SRC/AGENTS.md" "$TARGET/AGENTS.md"` in neue Projekte. Änderungen müssen in beiden Dateien gleich erfolgen; `verify.sh` (Abschnitt 1) prüft die Existenz im Zielprojekt.
- **Verzeichnisse im Repo:** `definitions/app/` (SPA-Frontend + Server; `setup.sh` verteilt es als `app/` in Zielprojekte — im Repo existiert **kein** Root-`app/`), `tools/` (Python-Werkzeuge inkl. Tests), `definitions/` (Single Source of Truth: Agenten, Tools, Skills, Vorlagen), `docs/`, `wissen/` (OKF-Bundle). Es gibt **keine** `frontend/`, `backend/`, `infra/`, `packages/`-Struktur — die Scope-Zuordnung orientiert sich an den realen Verzeichnissen.
- **Befehle im Projekt:** Python/pytest (`python3 -m pytest`), `bash tools/graphify_setup.sh .`, `python3 tools/qmd_wissen.py`, `bash start.sh`, `bash definitions/verify.sh` (ein Root-`verify.sh` gibt es nicht). Es gibt kein `package.json`/`Makefile`/`pyproject.toml` im Root.
- **Agenten-/Skill-Definitionen** (`.opencode/agents/*.md`, `.opencode/skills/`) sind installierte Kopien aus `definitions/`; Regeländerungen dort sind kein Bestandteil der AGENTS-Umstrukturierung (nur Verweise).

# Akzeptanzkriterien

- **AK-1 (Schlanke Root):** Die Root-`AGENTS.md` hat höchstens 150 Zeilen und enthält repo-weite Fakten, globale Befehle, Git-/PR-Regeln, übergreifende Leitplanken und Verweise — keine Wiederholung von Bereichsregeln.
- **AK-2 (Kein Verlust):** Jede kritische Regel (exakte Befehle inkl. Flags, Sicherheitsgrenzen, Stolperfallen, projektspezifische Konventionen) ist nach dem Umbau auffindbar; der Nachweis erfolgt über die Klassifikationstabelle in der Planung (jeder Originalabschnitt → Zielort).
- **AK-3 (Scope-Dateien):** Unterverzeichnis-`AGENTS.md`-Dateien entstehen nur für real existierende Verzeichnisse mit eigenen Regeln; sie wiederholen keine Root-Regeln.
- **AK-4 (Progressive Disclosure):** Tiefe Workflows stehen in `docs/agents/<thema>.md`; die Root- oder Scope-Datei enthält nur den einzeiligen Trigger-Verweis.
- **AK-5 (Prüf-Stopp):** Vor dem Schreiben liegt eine kompakte Zielstruktur plus `DELETE`-Liste vor; die Löschliste ist fachlich bestätigt. Nichts Kritisches wird stillschweigend entfernt.
- **AK-6 (Verifikation):** Alle referenzierten Pfade und Befehle existieren; es gibt keine widersprüchlichen oder doppelten Regeln zwischen Root- und Unterverzeichnis-Dateien; die vorhandenen Prüfungen (`verify.sh`) bleiben grün.
- **AK-7 (Spiegel bleibt):** Root-`AGENTS.md` und `definitions/AGENTS.md` bleiben identisch, `definitions/setup.sh` verteilt weiterhin eine gültige Root-Datei; neue Unterverzeichnis-/`docs/agents`-Dateien werden bei Bedarf in `definitions/` gespiegelt und vom Setup mitverteilt.
- **AK-8 (Doku):** Aufgaben-/Index-Eintrag, Entscheidungslog (falls Entscheidungen getroffen werden) und Projekt-Log sind aktualisiert.

# Betroffene Dateien (vorläufig, planner bestätigt)

- `AGENTS.md` (Root, Umbau)
- `definitions/AGENTS.md` (Spiegel, muss identisch bleiben)
- `docs/agents/*.md` (neu, ausgelagerte Workflows)
- `definitions/app/AGENTS.md`, `tools/AGENTS.md`, ggf. `definitions/AGENTS.md`-Ergänzungen (neue Scope-Dateien, nur wo eigene Regeln existieren)
- `definitions/setup.sh` (Verteilung der neuen Dateien, falls nötig)
- `definitions/verify.sh` (Existenz-/Konsistenzprüfung, falls nötig)
- `wissen/aufgaben/a59-agents-md-refactoring.md`, `wissen/aufgaben/index.md`, `wissen/log.md`

# Risiken & Leitplanken

- **Keine parallelen Edits an `AGENTS.md`:** A54/A58 und weitere Sessions haben ggf. eigene AGENTS-Änderungen; vor dem Umbau den aktuellen Stand einfrieren und mit dem Master abstimmen.
- **Verteilte Kopien:** Änderungen an Root-Regeln wirken in neue Projekte über `setup.sh`; keine Datei nur an einer Stelle ändern.
- **Rückverfolgbarkeit:** Die Klassifikationstabelle (Originalabschnitt → KEEP/MOVE/EXTRACT/DELETE) gehört in die Planung/Ergebnisse, damit der Prüf-Stopp nachvollziehbar ist.
- **Keine Freigabe vorhanden:** `freigabe` fehlt bewusst (fail-closed); Umsetzung erst nach `freigabe: true` durch die Projektleitung.

# Fragen an die Projektleitung

**Q1 – Prüf-Stopp-Auslegung:** Der Arbeitsablauf verlangt die Bestätigung der Zielstruktur und der `DELETE`-Liste vor dem Schreiben. Reicht dafür die ohnehin nötige Planungs-/Freigabestufe (Plan mit Klassifikationstabelle und `DELETE`-Liste → `freigabe: true`), oder soll zusätzlich eine separate Bestätigung vor dem Coder-Lauf erfolgen?
> **Entscheidung (Master im Auftrag der Projektleitung, 2026-12-14):** Der Planungs-/Freigabe-Schritt **ist** der Prüf-Stopp — kein separater zweiter Bestätigungsschritt. Der `planner` liefert Zielstruktur + Klassifikationstabelle/`DELETE`-Liste in der Planung; gesetzt wird erst nach `freigabe: true`.
> **Verarbeitet (Worker, 2026-12-14):** In der planner-Planung berücksichtigt; keine weitere Rückfrage nötig.

**Q2 – Scope-Zuschnitt:** Sollen Unterverzeichnis-`AGENTS.md` nur für `definitions/app/`, `tools/` und `definitions/` entstehen (die realen Bereiche mit eigenen Regeln), oder ausdrücklich auch für `docs/` und `wissen/`?
> **Entscheidung (Master im Auftrag der Projektleitung, 2026-12-14):** Unterverzeichnis-`AGENTS.md` nur für **`definitions/app/`** und **`tools/`** (dort existieren eigene Regeln). `definitions/`, `docs/` und `wissen/` bekommen keine eigenen Scope-Dateien; tiefe Workflows gehen nach `docs/agents/` mit Trigger-Verweis aus der Root-Datei. `definitions/` bleibt Single Source of Truth.
> **Verarbeitet (Worker, 2026-12-14):** An den `planner` weitergegeben (inkl. Verteilmechanik `definitions/*` → Zielpfad); Scope wird nicht ausgeweitet.

# Ergebnisse

- 2026-12-14: Aufgabe vom PM angenommen (PL-Auftrag „erweitern" im Chat). Inhalt = Vorschlag A59 „AGENTS.md verschlanken (3-Schichten-Modell)" plus detaillierte Leitlinien, Arbeitsablauf und Akzeptanzkriterien der Projektleitung. Noch keine Planung, keine Umsetzung, keine Freigabe.
- 2026-12-14 (Master, Kontrolle der A59-Aufgabe): Form geprüft — Kennung/Titel `A59: …` + Dateiname `a59-agents-md-refactoring.md`, `task_status: offen`, `phase: 2 Planung`, `owner: ai`, **kein `freigabe`** (fail-closed, korrekt); Index-Eintrag vorhanden. **Sachkorrekturen:** `app/` → `definitions/app/` (ein Root-`app/` existiert nur im verteilten Zielprojekt), `bash verify.sh` → `bash definitions/verify.sh`, Scope-Liste und Q2-Default auf die realen Verzeichnisse umgestellt. **Offen:** `planner`-Inventur + Klassifikationstabelle (Originalabschnitt → KEEP_ROOT/MOVE_SUBDIR/EXTRACT_DOC/DELETE) als Prüf-Stopp, danach Freigabe durch die Projektleitung. Keine Umsetzung, kein AGENTS-Edit.
- 2026-12-14 (Master, Entscheid im PL-Auftrag): Q1 = Planung/Freigabe ist der Prüf-Stopp; Q2 = Scope-Dateien nur `definitions/app/AGENTS.md` und `tools/AGENTS.md`, alles Übrige über Root + `docs/agents/`. Auftrag an den `planner`: Inventur + Klassifikationstabelle + Zielstruktur, keine Umsetzung, keinen AGENTS-Edit; danach `task_status: geplant` und Freigabe einholen.
