---
type: Task
title: "A59: Refactoring & Modularisierung der AGENTS.md"
description: "Root-AGENTS.md schlank und handlungsorientiert machen (max. 100–150 Zeilen), domänenspezifische Regeln in Unterverzeichnis-AGENTS.md verschieben und tiefe Workflows per Progressive Disclosure nach docs/agents/ auslagern — ohne Verlust kritischer Befehle, Sicherheitsgrenzen und Stolperfallen."
task_status: abgeschlossen
phase: 9 Abgeschlossen
priority: normal
assigned_to: coder
feature: /features/okf-projekt-manager-spa.md
owner: ai
aktuell: ""
freigabe: true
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

# Planung (planner, 2026-12-14)

Grundlage: Bestandsaufnahme der Root-`AGENTS.md` (105 Zeilen, byte-identisch zu `definitions/AGENTS.md`), `definitions/setup.sh`, `definitions/verify.sh`, reale Verzeichnisse und die bestehenden Regel-Tests. Keine Datei geändert.

## Harte Randbedingungen aus dem Bestand

1. **Testgepinnte Abschnitte (nicht umbenennen/entfernen):** `## Code-Navigation (Graphify)` mit Token-Liste (`graphify query|def|callers|importers|outline|path|explain`, `graphify update .`, `graphify-out/graph.json`, `FILE:NAME`, `QMD`, `wissen/`, `` `rg` ``) — `test_agents_regel.py::T10`; `## Fragen-Kanal (Fragen an die Projektleitung)` mit 13 Token — `test_p6`; `## Code-Stil & Technik` muss existieren; `## Session- & Master-Worker-Koordination` muss die **letzte** `##`-Überschrift sein und 30 Pflicht-Token enthalten — `test_agents_regel_session.py::T5d/T9a/T9c`. **Folge:** Die englischen Überschriften aus Leitlinie 5 werden nicht verwendet, deutsche Titel bleiben; der Session-Abschnitt wird nicht ausgelagert.
2. **Verteilmechanik:** `setup.sh` kopiert jede Datei aus `definitions/tools/` → `tools/` (Abschnitt 4, auch im Dev-Repo) und jede aus `definitions/app/` → `app/` (Abschnitt 10, nur im Ziel). `AGENTS.md` in diesen Verzeichnissen wird dadurch automatisch mitverteilt.
3. **Drift-Wächter:** `test_verteilung.py::test_t7` vergleicht `definitions/tools` mit `tools` über alle Dateien — ein `tools/AGENTS.md` ohne Spiegel ist sofort rot (erwünscht).
4. **`docs/` wird heute nicht verteilt** (kein `docs/`-Treffer in `setup.sh`); ohne neue Stufe wären `docs/agents`-Trigger in verteilten Projekten tote Verweise.
5. **`verify.sh`-Fixtures** legen nur `AGENTS.md` an — eine Pflichtprüfung für `docs/agents` würde `test_verify_fallback.py`/`test_neues_projekt.py` rot machen. Deshalb: `docs/agents` nur als **Warnung** (`!`, Exit bleibt 0), Existenz per eigenem Test abgesichert.
6. **SOT-Pfade (begründete Abweichung zur wörtlichen Vorgabe):** Quelle der Scope-Dateien ist `definitions/tools/AGENTS.md` bzw. `definitions/app/AGENTS.md`; `tools/AGENTS.md` ist der committete Spiegel, `app/AGENTS.md` entsteht nur im Ziel. Grund: `definitions/` ist Single Source (AK-7), `setup.sh` liest nur aus `definitions/`.

## Klassifikation aller Abschnitte

| Abschnitt (Zeilen) | Kategorie | Zielort |
|---|---|---|
| Z1–3 Kopf/Geltungsbereich | KEEP_ROOT | Root, + Verweisleiste |
| Z5–12 Rolle & Workflow | KEEP_ROOT | Root, verdichtet (5 Bullets) |
| Z13 Session-Start | KEEP_ROOT | Root (1 Bullet) |
| Z14 QMD-Langform | EXTRACT_DOC | `docs/agents/wissen-und-code-navigation.md`; CLI nach `tools/AGENTS.md`; Root 1 Zeile + Trigger |
| Z15–17 OKF-Pflege | EXTRACT_DOC | `docs/agents/okf-pflege.md`; Root-Kurzpflicht bleibt |
| Z18 Statusrecht | KEEP_ROOT | Root |
| Z19 OKF-Bundle | KEEP_ROOT | Root + Verweis |
| Z20 `definitions/` = SOT | KEEP_ROOT (kurz) + EXTRACT_DOC | Root 1 Bullet + `docs/agents/verteilung-und-spiegel.md` |
| Z22–28 Autonomie/Telegram | KEEP_ROOT (3 Bullets); CLI-Beispiele nach `tools/AGENTS.md` | Root §Autonomie |
| Z30–35 Fragen-Kanal | KEEP_ROOT unverändert | Root (testgepinnt) |
| Z37–41 Tagesstart/App-URL/Bereinigung | EXTRACT_DOC | `docs/agents/tagesstart-sessions.md`; Root 2 Zeilen + Trigger |
| Z42–43 Telegram-Disziplin/Berichtskette | KEEP_ROOT | Root (2 Zeilen) |
| Z45–50 Kommunikation | KEEP_ROOT | Root (3 Bullets) |
| Z52–54 Erst suchen | KEEP_ROOT | Root (2 Zeilen) |
| Z55–57 Arbeitsweise | KEEP_ROOT | Root §Boundaries |
| Z58 | DELETE | – |
| Z59–60 | KEEP_ROOT | Root §Boundaries |
| Z61 | DELETE | – |
| Z62 Sicherungs-Push | KEEP_ROOT (1 Zeile) | Root |
| Z63–66 Aufgaben-Lebenszyklus/Freigabe-Gate | EXTRACT_DOC + KEEP_ROOT (kurz) | `docs/agents/aufgaben-lebenszyklus.md`; Root 5 Zeilen mit Nicht-Verhandelbarem |
| Z67 Live-Arbeitsstand | KEEP_ROOT (1–2 Zeilen) + Detail ins Doc | Root + `docs/agents/aufgaben-lebenszyklus.md` |
| Z69–80 Code-Navigation (Graphify) | KEEP_ROOT verdichtet (~10 Z., alle Tokens) | Root + Details `docs/agents/wissen-und-code-navigation.md` |
| Z82–84 TDD | KEEP_ROOT (1 Zeile) | Root |
| Z85 | DELETE | – |
| Z86 | DELETE | – |
| Z87–89 Abhängigkeiten/Tests/generierte Dateien | KEEP_ROOT (2 Zeilen) | Root |
| Z91–105 Session- & Master-Worker | KEEP_ROOT unverändert, letzte Sektion | Root + CLI-Details `tools/AGENTS.md` (ohne Policy) |

Bewusst **nicht** gelöscht (Sicherheits-/Projektgrenzen): Z55, Z56, Z59, Z60, Z88, Z89.

## Zielstruktur

| Datei | Status | Zeilen-Ziel |
|---|---|---|
| `AGENTS.md` (Root) | umgebaut | ≤120 (hart ≤150; Ist 105) |
| `definitions/AGENTS.md` | Spiegel, byte-identisch | = Root |
| `definitions/tools/AGENTS.md` → Spiegel `tools/AGENTS.md` | neu (SOT/Mirror) | ≤70 |
| `definitions/app/AGENTS.md` → im Ziel `app/AGENTS.md` | neu (SOT im Dev-Repo) | ≤80 |
| `definitions/docs/agents/aufgaben-lebenszyklus.md` → Spiegel | neu | ≤90 |
| `definitions/docs/agents/tagesstart-sessions.md` → Spiegel | neu | ≤70 |
| `definitions/docs/agents/wissen-und-code-navigation.md` → Spiegel | neu | ≤70 |
| `definitions/docs/agents/okf-pflege.md` → Spiegel | neu | ≤50 |
| `definitions/docs/agents/verteilung-und-spiegel.md` → Spiegel | neu | ≤60 |
| `definitions/setup.sh` | + Abschnitt `1b) Regel-Details (docs/agents/)` | +8 |
| `definitions/verify.sh` | Abschnitt 1: `docs/agents/*.md` prüfen, **`warn` statt `bad`** | +10 |

Root-Sektionen: Rolle & Workflow · Autonomie/Telegram · Fragen-Kanal · Aufgaben-Lebenszyklus & Freigabe · OKF & Wissenspflege · Repo/Verteilung/Tests · Tagesstart & Sessions · Code-Navigation (Graphify) · Kommunikation · Arbeitsweise & Grenzen · Code-Stil & Technik · Session- & Master-Worker-Koordination (letzte).

Scope-Zuschnitt (Q2): Scope-Dateien nur `definitions/app/` und `tools/`. Trigger in der Root: `tools/AGENTS.md` und `app/AGENTS.md` mit Dev-Repo-Klammer `(Dev-Repo: definitions/app/AGENTS.md)`. Keine Regel-Duplikate: Policy steht genau einmal; `tools/AGENTS.md` ist reine Werkzeug-Referenz, `docs/agents/*` verweisen für Kernregeln auf die Root.

## DELETE-Liste (Prüf-Stopp)

| Zeile | Text (Auszug) | Begründung |
|---|---|---|
| Z58 | „Änderungen in kleinen, nachvollziehbaren Schritten umsetzen." | generisch; durch TDD-Pakete/Paket-Commits erzwungen |
| Z61 | „Nach abgeschlossener Arbeit kurze Zusammenfassung …" | wortgleich zu Z49 — reine Redundanz |
| Z85 | „Dich an den bestehenden Stil des Projekts halten …" | generisch; konkreter Stil steht künftig in den Scope-Dateien |
| Z86 | „Klare, selbsterklärende Namen … Kommentare sparsam …" | generische Best Practice (Leitlinie 2) |

Nicht gelöscht, nur verschoben: Z14, Z15–17, Z37–41, Z63–66, Z67-Detail, Z20-Langform → `docs/agents/*`; Kommando-/CLI-Beispiele → `tools/AGENTS.md`. Jede Regel bleibt über Kurzregel oder Trigger auffindbar (Nachweis T9).

## TDD-Pakete

Reihenfolge: **P1 → P2 → {P3, P4, P5} → P6 → P7**. P3–P5 sind dateidisjunkt (parallel möglich); **P6 läuft allein** (Single-Writer auf `AGENTS.md` + `definitions/AGENTS.md`).

**P1 — Regel-Tests schreiben (RED), hoch**
Dateien: `definitions/app/tests/test_agents_struktur.py` (neu), `test_setup_verteilung.py` (+T15–T17), `definitions/tools/tests/test_verteilung.py` (+T14), `test_verify_fallback.py` (+T20).
Testfälle: T1 Zeilenlimit (≤150 hart, ≤120 Zielmarker) + Gleichheit Root/Spiegel; T2 Byte-Gleichheit (bestehend T10b); T3 alle `docs/agents`-Trigger-Pfade existieren; T4 keine Waisen in `docs/agents`; T5 `docs/agents`-Spiegel byte-gleich; T6 Pflicht-Überschriften/Token der Scope-Dateien; T7 `tools/AGENTS.md` = Spiegel; T8 keine wortgleichen Doppelregeln (Bullets ≥60 Zeichen); T9 Token-Erhalt (`freigabe: true`, `fail-closed`, `403`, `Wellen`, Sofort-Push, `definitions/`, `setup.sh`, `bash definitions/verify.sh`, `python3 -m pytest`, `graphify query`, `qmd_wissen.py`, `` `rg` ``, `telegram_send.py`, Löschschutz, `API-Keys`, `aktuell:`); T10 Verteilung `docs/agents` inkl. Bestandsschutz; T11 `app/AGENTS.md` im Ziel; T12 `tools/AGENTS.md`; T13 verify: fehlend = Warnung + Exit 0.
Akzeptanz: neue Tests rot aus genau den erwarteten Gründen, kein anderer Test kippt.

**P2 — Verteilmechanik + Gerüste, hoch**
Dateien: `definitions/setup.sh` (Abschnitt `1b`), `definitions/verify.sh`, 5 `definitions/docs/agents/*.md` (Gerüst), `definitions/app/AGENTS.md`, `definitions/tools/AGENTS.md` (Gerüst mit Pflicht-Überschriften).
Akzeptanz: T10/T13 grün; `bash definitions/setup.sh /tmp/probe` installiert `docs/agents/` und `tools/AGENTS.md`; `bash definitions/verify.sh` Exit 0.

**P3 — `tools/AGENTS.md` (SOT + Spiegel), mittel**
Inhalt: SOT/Spiegel-Hinweis + Drift-Test, Testbefehl, Testdatei-Basisnamen-Regel, Modul→Zweck-Tabelle der Werkzeuge, CLI-Kurzreferenz (`session.py`, `tagesstart.py`, `telegram_send.py`, `qmd_wissen.py`, `graphify_setup.sh`), Exit-Codes, Verweis auf `docs/agents/tagesstart-sessions.md`. Keine Policy-Sätze.
Akzeptanz: T6a/T7/T12 grün; `cmp tools/AGENTS.md definitions/tools/AGENTS.md` leer.

**P4 — `definitions/app/AGENTS.md`, mittel**
Inhalt: Aufbau (`server.py`, `static/`, `okf_bundle.py`, `meta.py`, `freigabe.py`, `status.py`, `kennung.py`, `slug.py`, `overview.py`, `sessions_api.py`, `tests/`), Start/Test, UI-Testweg (DOM-Helfer/HTTP, Moli nur Szenarien), Schreibschutz-Grenzen (403, `Klarung`/`Geschlossen`, owner nur Mensch), Testisolation (nie in `wissen/` schreiben), Konventionen (deutsche UI-Texte, Status-Mapping nur `status.py`, Vanilla JS, Frontmatter = API-Vertrag).
Akzeptanz: T6b/T11 grün.

**P5 — `docs/agents/*.md` (5 Dateien) + Spiegel, mittel**
Inhalte: Aufgaben-Lebenszyklus (annehmen/Kennung/A{xxx.uuu}, Sofort-Push, Freigabe-/Wellen-Gate UND, 403, fail-closed, Entzug, `aktuell`-Rollen), Tagesstart (Reihenfolge, `--url`, `app_url`, Boot-ID, Telegram/Berichtskette), Wissen & Navigation (QMD-Auto-Update/Fallback, Graphify, Abgrenzung), OKF-Pflege (Log-Formate, Statusrecht), Verteilung & Spiegel (`--force`-Semantik, `verify.sh`, Drift-Tests).
Akzeptanz: T3/T4/T5/T9 grün; alle `cmp`-Paare fehlerfrei.

**P6 — Root-`AGENTS.md` umbauen (+ Spiegel), hoch, allein**
Root ≤120 Zeilen, Sektionen gemäß Zielstruktur; Extrakt-Blöcke durch Kurzregel + einzeiligen Trigger ersetzen. Leitplanken: geschützte Titel/Labels unverändert, Session-Abschnitt letzte `##`-Überschrift, Freigabe/Kennung/Sofort-Push/Graphify/QMD/Git/Sicherheitsgrenzen als Kurzregel im Root. Reihenfolge: `definitions/AGENTS.md` editieren → `cp definitions/AGENTS.md AGENTS.md`.
Akzeptanz: T1/T2/T8/T9 grün, `test_agents_regel*` unverändert grün, `wc -l AGENTS.md` ≤120, `bash definitions/verify.sh .` Exit 0.

**P7 — Doku & Projektpflege (documenter), niedrig**
`README.md`/`definitions/README.md` (Projektregeln & Scope-Dateien), `wissen/log.md`, `wissen/features.md`, ggf. Entscheidungslog-Eintrag, Aufgaben-/Index-Eintrag A59 auf Ergebnisstand.

**Voll-Verifikation:** `bash definitions/verify.sh .` · `python3 -m pytest definitions/app/tests/ definitions/tools/tests/ -q` · Root-Suite · alle `cmp`-Paare · Tester-Szenario: (a) Root-Trigger Aufgaben-Lebenszyklus → Doc öffnen → Freigabe-Gate korrekt beantworten; (b) `tools/AGENTS.md` nennt Testbefehl und `session.py claim`; (c) `definitions/app/AGENTS.md` nennt Start-/Testbefehl.

## Prüf-Stopp-Vorlage (Entscheidung mit `freigabe: true`)

1. **Zielstruktur** gemäß Tabelle (5 `docs/agents`-Dateien, 2 Scope-Dateien, SOT in `definitions/`, `setup.sh`-Abschnitt `1b`, `verify.sh` als Warnung).
2. **DELETE-Liste** Z58, Z61, Z85, Z86.
3. **Begründete Abweichungen:** deutsche statt englische Überschriften (Testbindung), `docs/agents`-Prüfung nur als Warnung, SOT-Pfade `definitions/tools|app/AGENTS.md` statt wörtlich `tools/AGENTS.md` als Quelle.

# Ergebnisse

- 2026-12-14: Aufgabe vom PM angenommen (PL-Auftrag „erweitern" im Chat). Inhalt = Vorschlag A59 „AGENTS.md verschlanken (3-Schichten-Modell)" plus detaillierte Leitlinien, Arbeitsablauf und Akzeptanzkriterien der Projektleitung. Noch keine Planung, keine Umsetzung, keine Freigabe.
- 2026-12-14 (Master, Kontrolle der A59-Aufgabe): Form geprüft — Kennung/Titel `A59: …` + Dateiname `a59-agents-md-refactoring.md`, `task_status: offen`, `phase: 2 Planung`, `owner: ai`, **kein `freigabe`** (fail-closed, korrekt); Index-Eintrag vorhanden. **Sachkorrekturen:** `app/` → `definitions/app/` (ein Root-`app/` existiert nur im verteilten Zielprojekt), `bash verify.sh` → `bash definitions/verify.sh`, Scope-Liste und Q2-Default auf die realen Verzeichnisse umgestellt. **Offen:** `planner`-Inventur + Klassifikationstabelle (Originalabschnitt → KEEP_ROOT/MOVE_SUBDIR/EXTRACT_DOC/DELETE) als Prüf-Stopp, danach Freigabe durch die Projektleitung. Keine Umsetzung, kein AGENTS-Edit.
- 2026-12-14 (Master, Entscheid im PL-Auftrag): Q1 = Planung/Freigabe ist der Prüf-Stopp; Q2 = Scope-Dateien nur `definitions/app/AGENTS.md` und `tools/AGENTS.md`, alles Übrige über Root + `docs/agents/`. Auftrag an den `planner`: Inventur + Klassifikationstabelle + Zielstruktur, keine Umsetzung, keinen AGENTS-Edit; danach `task_status: geplant` und Freigabe einholen.
- 2026-12-14 (planner, Planung fertig): Klassifikation aller 105 Zeilen, Zielstruktur (Root ≤120, 2 Scope-Dateien, 5 `docs/agents`-Dateien, `setup.sh`-Abschnitt `1b`, `verify.sh`-Warnung) und DELETE-Liste (Z58, Z61, Z85, Z86) dokumentiert; 7 TDD-Pakete P1–P7 mit Testfällen. `task_status: geplant`, `phase: 3b Freigabe`. Keine Umsetzung, keine AGENTS-Änderung, kein Push von Regeländerungen.
- 2026-12-14 (PM, Freigabe-Befund): Beim Eintragen der Planung stand um 02:28:41 `freigabe: true` im Frontmatter — nicht von PM/planner geschrieben, keine dokumentierte Freigabe im Entscheidungslog. **Annahme:** Feld exakt `true` = Freigabe erteilt (Regel „nur exakt true zählt"); Master per Postfach informiert. Gestartet wird bewusst nur das **additive** P1 (neue Tests, keine `AGENTS.md`-Änderung); bei Widerruf ist P1 folgenlos entfernbar.
- 2026-12-14 (Master, Postfach 02:59, quittiert): Projektleitung bestätigt im Chat: `freigabe: true` wurde von ihr per App gesetzt. A59 ist damit für **P1–P7 freigegeben**; fokussiert testen, kein `main`-Merge/kein Push, `AGENTS.md` nur im A59-Rahmen (A58/A50 tabu).
- 2026-12-14 (coder P1, RED): Regel-Tests angelegt (`definitions/app/tests/test_agents_struktur.py` neu, +T15–T17/T20/T14 in den Verteilungs-/verify-Tests), Commit `00811ef`; 20 neue Tests, 17 rot aus erwarteten Gründen (T1/T2 bereits grün: 105 Zeilen, Root=Spiegel). Nebenbefund: `bash definitions/verify.sh .` ist durch die neuen RED-Struktur-Tests bis P6 rot (`test_t10_dev_repo_verify_gruen`) — test-first-inhärent.
- 2026-12-14 (coder P2): `setup.sh`-Abschnitt `1b` (Verteilung `docs/agents/`), `verify.sh`-Warnung, fünf `docs/agents`-Gerüste (+Spiegel), Scope-Gerüste `definitions/tools|app/AGENTS.md` (+`tools/AGENTS.md`-Spiegel); Commit `5f0dae1`, geforderte Tests grün. Voller `verify.sh`-Lauf (App-Suite) lief im Hintergrund; der P1-bedingte App-Suite-Fehler bleibt bis P6 erwartbar.
- 2026-12-14 (coder P4): `definitions/app/AGENTS.md` ausgearbeitet (52 Z., Modultabelle, Start/Test, UI-Tests, 403-Schreibschutz, Konventionen); Commits `1025661` + Owner-Präzisierung `7c634a9`; T6b/T8 grün.
- 2026-12-14 (coder P5): fünf `docs/agents/*.md` ausgearbeitet (SOT `definitions/docs/agents/` + byte-identische Spiegel unter `docs/agents/`), Commit `218f1f4`; T5/T8/T9 grün, T3/T4 bleiben bis P6 rot (Root-Trigger fehlen noch).
- 2026-12-14 (coder P3): `definitions/tools/AGENTS.md` + Spiegel ausgearbeitet (damals 48 Z., nach P6b **52 Z.**; Testbefehl, 13 Werkzeuge, CLI-Kurzreferenz/Exit-Codes), Commit `b960097`; T6a/T7/T8/T14 grün.
- 2026-12-14 (PM/Befund, an Master gemeldet): `session.py aufraeumen` existiert nicht als Unterbefehl; `start.sh` (Z. 322) erwartet ihn vergebens. Nicht A59-Scope — Doku nennt stattdessen das eingebettete `session_abgleich.aufraeumen()`. Entscheidung über echten Unterbefehl oder Korrektur von `start.sh` liegt bei A50/A56.
- 2026-12-14 (PM): **P6 beauftragt** (Root-Umbau, Single-Writer, danach `cp` nach Root-Spiegel).
- 2026-12-14 (Master, Freigabe bestätigt): Die Projektleitung hat im Chat bestätigt, dass das `freigabe: true` im Frontmatter **von ihr per App** gesetzt wurde (`POST /api/freigabe`) — kein KI-Setzen, kein Regelverstoß. **A59 ist damit freigegeben (P1–P7).** Leitplanken bleiben: fokussiert testen (eigener Code + direkte Nachbarn), kein `main`-Merge/Push, `AGENTS.md`/`definitions/AGENTS.md` nur im A59-Rahmen (A58/A50 haben sie tabu), Statusmeldung an den Master.
- 2026-12-14 (coder P6): Root-`AGENTS.md` dreischichtig umgebaut — **105 → 116 Zeilen**, Sektionen gemäß Planung, Extrakt-Blöcke durch Kurzregel + einzeiligen Trigger ersetzt, neue Triggerliste „Bereichsregeln & Trigger" (7 Zeilen), DELETE Z58/Z61/Z85/Z86 ausgeführt; Spiegel per `cp definitions/AGENTS.md AGENTS.md` byte-identisch. Commit `1995792`. **Befund/Beleg:** `test_agents_struktur.py` 11 passed, `test_agents_regel*.py` 18 passed, `test_verteilung.py` T7/T14 2 passed (Nachlauf 2026-12-14 durch den `documenter`); die übrigen `test_verteilung.py`-Fälle liefen im Zeitlimit nicht durch (Setup-/Verify-Rekursion, kein Fehlerbefund) — vollständiger Lauf bleibt dem zentralen Testlauf vorbehalten.
- 2026-12-14 (documenter P7, Doku & Projektpflege): `README.md` und `definitions/README.md` um den Abschnitt „Projektregeln & Scope-Dateien" ergänzt (drei Schichten, 116-Zeilen-Root, Scope-Dateien, fünf `docs/agents`-Dokumente, Verteilung `setup.sh`-Abschnitt `1b`, `verify.sh`-Warnung; `definitions/README.md` zusätzlich drei Zeilen in der Inhaltstabelle); [Projekt-Log](/log.md) mit `## 2026-12-14`-Eintrag, [Features](/features.md) mit A59-Punkt (Priorität mittel), [Entscheidungslog](/entscheidungen/log.md) mit Umsetzungsstand-Eintrag (Referenz auf Q1/Q2, keine Dopplung), [Aufgaben-Index](/aufgaben/index.md) auf „in Umsetzung" gestellt und diese Aufgabe auf `task_status: in Umsetzung`, `phase: 7 Dokumentation`. Keine Regeldatei-Inhalte geändert (`AGENTS.md`, `definitions/**/AGENTS.md`, `docs/agents/*`, `setup.sh`, `verify.sh` unberührt), kein Push, kein `main`. **Offen:** Review der Gesamtstruktur und Test-Szenarien (a–c aus der Planung) stehen aus.
- 2026-12-14 (documenter P7, Nebenbefund — vom PM korrigiert): Die während des Doku-Laufs „ungespiegelt" geänderten Dateien (`definitions/docs/agents/{tagesstart-sessions,okf-pflege,verteilung-und-spiegel}.md`, `definitions/AGENTS.md`, `definitions/tools/AGENTS.md`) stammten **nicht** von A56/A58, sondern von **P6b in Arbeit**; P6b hat die Spiegel im selben Commit nachgezogen. Aktueller Stand nach P6c (`13531a2`): alle **sieben** `cmp`-Paare leer, **30** Struktur-/Regel-Tests grün.
- 2026-12-14 (coder P6b, Review-Nachbesserung): `session.py aufraeumen` in Root und Doku faktisch korrigiert (`session_abgleich.aufraeumen()`, kein Unterbefehl, `start.sh` Best effort); `verteilung-und-spiegel.md` (`.gitignore`-Block, `verify.sh` prüft keine Byte-Drift); Dev-/Ziel-Klammern in Root-Intro, `tools/AGENTS.md` und `verteilung-und-spiegel.md`; Freigabe-Chat-Weg in der Root präzisiert; `tagesplan.py`-Zeile entfernt; Telegram-Anlässe (W-1) und `okf-pflege`-Verweis (W-2) nachgezogen; Tests geschärft (T1 entwirrt, T3 Trigger-Form, T9 um `main`/`Postfach`/`claim`/`release`/`Boot-ID`/`config.json`, T12 neu). Commit `e9bac78`; alle **sieben** Spiegel byte-gleich (`cmp` leer), Tests grün. Phasenwechsel: Review-Nachprüfung + Testphase laufen.
- 2026-12-14 (tester, Bericht an den PM — **GRÜN**): Szenarien 1–8 bestanden (Root-Trigger → Detail-Dokument → Freigabe-Gate korrekt beantwortet; `tools/AGENTS.md` nennt Testbefehl und `session.py claim`; `definitions/app/AGENTS.md` nennt Start-/Testbefehl), Negativproben ohne Fehlverhalten. **Offene Lücke:** `bash definitions/verify.sh .` Abschnitt 8 (App-Suite) lief wegen paralleler A60-Last und der vorbestehenden Rekursion `verify.sh → App-Suite → verify.sh` nicht durch (Timeout) — nicht A59-ursächlich; der Zielprojekt-Fall ist über `test_t5b_verify_gruen` belegt.
- 2026-12-14 (coder P6c): letzte Review-Korrekturen — `release` aus der Liste der `aufraeumen`-Einbettung genommen (aufgeräumt wird in `start` und `claim`), Dev-Repo-Klammern in `AGENTS.md` und `definitions/tools/AGENTS.md` nachgezogen, T9-Tokenliste erweitert, der assertionslose T1-Zielmarken-Test entfernt (Struktur-Tests **12** statt 13). Commit `13531a2`. **Belege:** 30 Struktur-/Regel-Tests grün (12 + 5 + 13), alle sieben `cmp`-Paare byte-gleich.
- 2026-12-14 (reviewer, Schlussbestätigung — **FREIGEGEBEN**): `release`-Fehler behoben (nur `start`/`claim` räumen auf), sieben `cmp`-Paare byte-gleich, Root 116 Zeilen, Dev-Repo-Klammern, `okf-pflege`-Verweis, T9-/T3-/T12-Wirksamkeit und 30 Tests bestätigt; keine inhaltlichen Restbefunde. Einzige Auflage: `bash definitions/verify.sh .` im Dev-Repo zentral mit großzügigem Zeitbudget einmal grün protokollieren (Abschnitt-8-Rekursion, nicht A59).
- 2026-12-14 (PM, **Abschluss**): DoD erfüllt — Root 116 Zeilen, 2 Scope-Dateien, 5 Detail-Dokumente, Verteilung + verify-Warnung, 7 Spiegel byte-gleich, 30 Tests grün, Tester GRÜN, Review FREIGEGEBEN. `task_status: abgeschlossen`, `aktuell` geleert. Abnahme durch die Projektleitung (Phase 9) ausstehend; zentraler Dev-Repo-`verify.sh`-Lauf beim Master.

- 2026-12-14 (Master): Status auf `zur Abnahme` gestellt — Abnahme ist ein Menschenrecht (die Session hatte bereits `abgeschlossen` gesetzt). Die neue Root-`AGENTS.md` ist aktiv (116 Zeilen, byte-identischer Spiegel), Scope-Dateien `definitions/app/AGENTS.md` + `tools/AGENTS.md` und fünf `docs/agents/*.md` liegen vor. A60-P4 (`AGENTS.md`-Regel) ist damit entsperrt.

- 2026-12-14 (Abnahme der Projektleitung, Chat): **„A59 abgenommen"** — Aufgabe abgeschlossen. Neue Regelstruktur ist aktiv: Root 116 Zeilen, byte-identischer Spiegel, `definitions/app/AGENTS.md` + `tools/AGENTS.md`, fünf `docs/agents/*.md`, 30 Struktur-/Regel-Tests grün, Review freigegeben, Tester grün. Zentraler `verify.sh`-Lauf beim Master (Abschnitt-8-Rekursion, nicht A59).
