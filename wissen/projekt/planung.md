---
type: Plan
title: TDD-Aufgabenplan OKF-Projekt-Manager (SPA) — MVP
description: "Ergebnis der Planungsphase (planner): 17 Aufgaben A1–A17 mit Testfällen, Akzeptanzkriterien, Abhängigkeiten, Parallelisierung und PM-Entscheidungen zu den Risiken."
tags: [planung, aufgaben, tdd, mvp]
generated: { by: opencode/mimo-v2.6-pro, at: 2026-11-14T00:00:00Z }
status: freigegeben
---

# Grundlagen

Erstellt vom `planner` aus: `user-stories/us-1…7`, `technische-spec.md`, `phasen.md`, `prd.md`, `definitions/AGENTS.md`, `definitions/setup.sh`, `definitions/verify.sh`, bestehendem Teststil (`definitions/tools/tests/test_telegram_send.py`). Vom Projektmanager freigegeben (Risiken R1–R14 entschieden, siehe unten).

**Zielstruktur** (Quelle `definitions/app/`, Verteilung nach `<projekt>/app/`):

```
definitions/app/
  server.py          # Flask-App-Factory, Routen, JSON-Fehlerformat, CLI-Start
  okf_bundle.py      # Pfadschutz, Frontmatter-/Datei-I/O, atomares Schreiben, Bundle-Scan
  status.py          # Mapping task_status/status → 6 UI-Status + owner-Default
  overview.py        # Scan → Übersichtsliste
  nachtrag.py        # Nachtrag anfügen
  neu_aufgabe.py     # Aufgabe anlegen
  neu_welle.py       # Welle anlegen
  meta.py            # owner/Status setzen mit Rechteprüfung
  start_colab.py     # Colab-Startzelle (Port-Freigabe, Fallback)
  static/index.html
  static/style.css
  static/js/api.js       # fetch-Wrapper + Fehleranzeige
  static/js/liste.js     # Tabellen-/Filterrendering
  static/js/detail.js    # Detailansicht, Nachtrag, owner/Status
  static/js/formulare.js # Aufgabe/Welle anlegen
  static/js/projekt.js   # Entscheidungen-/Projekt-Ansicht
  static/js/app.js       # Router/Verdrahtung
  tests/                 # pytest (conftest.py + test_*.py)
```

**Verbindliche Testregeln für alle Aufgaben**
- Testbefehl Quelle: `python3 -m pytest definitions/app/tests -q`; installiert: `python3 -m pytest app/tests -q`.
- Tests arbeiten **ausschließlich** auf Fixture-Bundles unter `tmp_path` (Kopie einer Mini-Bundle-Vorlage). Das echte Bundle `/content/pmTool/wissen` wird von pytest **nie** beschrieben.
- Importstil: `sys.path.insert(0, str(Path(__file__).resolve().parents[1]))`.
- Jeder Task beginnt mit rotem Test (Red), dann Minimum-Implementierung (Green), dann Refactor.

# Aufgabenliste

## A1 — Fundament: `okf_bundle.py` (Pfadschutz, Frontmatter-I/O, Scan)

- **user_story:** US-7 (primär), US-1/2/3/4 (Basis) · **Priorität:** hoch · **Konfliktgruppe:** G1
- **Betroffene Dateien:** `definitions/app/okf_bundle.py`, `definitions/app/tests/conftest.py`, `definitions/app/tests/test_okf_bundle.py`, `definitions/app/tests/fixtures/bundle_min/**`
- **Abhängigkeiten:** keine — Startpunkt Backend-Kette

**Ziel:** Zentrale, getestete Zugriffsschicht: `resolve_path(rel)` mit Ausbruchsschutz (normalisiert, `realpath`-Präfix-Check, Symlink-Ausbruch), `lesen(pfad)` (strikt, Frontmatter via `yaml.safe_load`), `lesen_tolerant(pfad)` (ohne Frontmatter → `{}`), `set_meta(pfad, updates)` (nur Frontmatter-Keys, Body byte-identisch), `scan()` (alle `.md` außer `index.md`/`log.md`), atomares Schreiben (`tmp` + `os.replace`), `ist_reserviert(pfad)`. Framework-frei (kein Flask-Import).

**Akzeptanzkriterien**
- Pfade außerhalb `BUNDLE_ROOT` werden mit `BundlePfadFehler` abgewiesen — vor jedem Dateizugriff.
- `set_meta` verändert ausschließlich die angegebenen Frontmatter-Keys; übrige Keys und Body byte-identisch.
- Schreibvorgänge atomar: bei Fehler bleibt die Originaldatei unverändert.

**Testfälle (TDD)**
| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Pfad im Bundle | `resolve_path("aufgaben/a1.md")` | absoluter Pfad unter `BUNDLE_ROOT` |
| 2 | Ausbruch `..` | `resolve_path("../../etc/passwd")` | `BundlePfadFehler`, kein Zugriff |
| 3 | Absoluter Pfad | `resolve_path("/etc/passwd")` | `BundlePfadFehler` |
| 4 | Verschleierter Ausbruch | `aufgaben/../../x.md`, `a/%2e%2e/b.md` | `BundlePfadFehler` |
| 5 | Symlink-Ausbruch | Symlink im Bundle → außerhalb | `BundlePfadFehler` |
| 6 | Frontmatter lesen | Fixture `aufgaben/a1.md` | `fm["type"]=="Task"`, Body ohne `---`-Block |
| 7 | FM fehlt (strikt) | Datei ohne `---` | `FrontmatterFehler` |
| 8 | FM fehlt (tolerant) | `lesen_tolerant()` | `({}, volltext)`, keine Exception |
| 9 | FM-Erhalt | `set_meta(p, {"owner":"ai"})` | `type`/`title`/`user_story` unverändert, Body-SHA256 identisch |
| 10 | Atomarität | `os.replace` monkeypatch → `OSError` | Original byte-identisch, Exception propagiert |
| 11 | Scan | Bundle mit `index.md`, `log.md`, 2 Punkten | genau die 2 Nicht-Reservierten |
| 12 | Reserviert | `ist_reserviert` für `index.md`/`log.md`/Punkt | `True, True, False` |

## A2 — Status-Mapping `status.py`

- **user_story:** US-1, US-5 · **Priorität:** hoch · **Konfliktgruppe:** G2 (kein `conftest.py`)
- **Betroffene Dateien:** `definitions/app/status.py`, `definitions/app/tests/test_status.py`
- **Abhängigkeiten:** keine (reine Funktionen) — **parallel zu A1**

**Ziel:** `ui_status(frontmatter) -> (status, hinweis|None)` und `owner_default(frontmatter)` gemäß Mapping-Tabelle der Spec; keine Dateizugriffe.

**Akzeptanzkriterien:** Alle 11 Mapping-Zeilen 1:1 (parametrisierter Test); ohne `task_status` → `status` direkt, ohne beide → `("Offen","ohne Status")`; `pausiert` → `("Offen","pausiert")`; `owner` fehlt → `None`; unbekannte Werte ohne Exception.

**Testfälle (TDD)**
| # | Testfall | Erwartetes Ergebnis |
|---|---|---|
| 1 | Mapping vollständig (parametrisiert, alle 11 Paare) | exakt erwarteter UI-Status |
| 2 | `abgeschlossen` | `("Geschlossen", None)`, `owner_default` → `None` |
| 3 | `pausiert` | `("Offen", "pausiert")` |
| 4 | Welle ohne task_status (`status: In Arbeit`) | `("In Arbeit", None)` |
| 5 | Kein Statusfeld | `("Offen", "ohne Status")` |
| 6 | Unbekannter task_status | `("Offen", <wert>)`, keine Exception |
| 7 | owner-Defaults | `offen`→`ai`, `in Klärung`→`mensch`, `status: Klarung`→`mensch` |
| 8 | owner fehlt | `None` |

## A3 — Nachtrag anfügen `nachtrag.py`

- **user_story:** US-2 · **Priorität:** hoch · **Konfliktgruppe:** G3 · **Abhängigkeiten:** A1

**Ziel:** `anfuegen(bundle_rel_pfad, text, datum)`: Abschnitt `# Nachträge` am Dateiende anlegen bzw. am Ende ergänzen; Format `> **Nachtrag (Mensch, YYYY-MM-DD):** <Text>`; mehrzeilig zeilenweise als Blockquote; alles andere byte-identisch.

**Akzeptanzkriterien:** Bestehender Inhalt byte-identisch (SHA256-Präfixvergleich); nur anfügen; leere Eingabe → `EingabeFehler`, Datei unverändert; Format per Regex; Datum als injizierbarer Parameter.

**Testfälle (TDD)**
| # | Testfall | Erwartetes Ergebnis |
|---|---|---|
| 1 | Abschnitt fehlt | Datei endet mit `# Nachträge` + Markerzeile |
| 2 | Markerformat | Regex `^> \*\*Nachtrag \(Mensch, \d{4}-\d{2}-\d{2}\):\*\* .+$` trifft zu |
| 3 | Abschnitt vorhanden | 2 Einträge, alter unverändert/oberhalb |
| 4 | Inhaltsschutz | SHA256-Präfix identisch |
| 5 | Frontmatter unverändert | identisch inkl. `type` |
| 6 | Leere Eingabe | `EingabeFehler`, Datei-Hash unverändert |
| 7 | Mehrzeilig | zwei `>`-Zeilen, kein Formatbruch |
| 8 | Pfad außerhalb | `BundlePfadFehler`, keine Datei |
| 9 | Reserve `log.md` | nur anfügend erlaubt, Präfix-Hash identisch |

## A4 — Aufgabe anlegen `neu_aufgabe.py`

- **user_story:** US-3 · **Priorität:** hoch · **Konfliktgruppe:** G4 · **Abhängigkeiten:** A1

**Ziel:** `anlegen({titel, ziel, akzeptanz[], prioritaet, welle?, user_story?})` → `aufgaben/<slug>.md` im Phasen-Format inkl. `owner: ai`, `task_status: offen`, `phase: 2 Planung`, `assigned_to: coder`; Slug-Normalisierung (Umlaute → ASCII, Sonderzeichen → `-`, max. 60), Kollisionssuffix `-2`, `-3`.

**Akzeptanzkriterien:** Frontmatter exakt nach Phasenmodell + `owner: ai`; Body mit `# Ziel`, `# Akzeptanzkriterien`, `# Testfälle (TDD)`, `# Kontext`, `# Betroffene Dateien`, `# Ergebnisse`; ungültige Eingaben → `EingabeFehler` ohne Datei; nie überschreiben; OKF-konform (`---\n` Beginn, genau ein `\n` am Ende); sofort als `Offen`/`ai` sichtbar (Integrationstest mit A2/A8).

**Testfälle (TDD)**
| # | Testfall | Erwartetes Ergebnis |
|---|---|---|
| 1 | Happy Path | Datei existiert, Rückgabe = relativer Pfad |
| 2 | Frontmatter | `type: Task`, `task_status: offen`, `phase: 2 Planung`, `priority`, `assigned_to: coder`, `owner: ai` |
| 3 | user_story-Verweis | Feld gesetzt |
| 4 | Body-Abschnitte | alle 6 Überschriften vorhanden |
| 5 | Akzeptanzliste | 3 Einträge als `- `-Zeilen |
| 6 | Slug | `Übersicht: Status & owner!` → `uebersicht-status-owner.md` |
| 7 | Kollision | zweite Datei `…-2.md`, erste unverändert |
| 8 | Ungültige Eingaben (je einzeln) | `EingabeFehler`, Dateianzahl unverändert |
| 9 | Pfad-Traversal im Titel | Datei bleibt in `aufgaben/`, Slug bereinigt |
| 10 | Zeilenende | letztes Byte `\n` |

## A5 — Welle anlegen `neu_welle.py`

- **user_story:** US-4 · **Priorität:** hoch · **Konfliktgruppe:** G5 · **Abhängigkeiten:** A1 — parallel zu A4

**Ziel:** `anlegen({titel, ziel, status, owner})` → `wellen/<kuerzel>.md` mit `type: Welle`, `title`, `status` (nur 6 UI-Werte), `owner`, Body `# Ziel` + `# Aufgaben` (Linkliste, leer startend). Ordner `wellen/` bei Erstanlage erzeugen.

**Akzeptanzkriterien:** Ordner wird angelegt; Status/owner validiert (sonst `EingabeFehler` ohne Datei); Kollisionssuffix; erscheint in `GET /api/wellen` (Integrationstest).

**Testfälle (TDD)**
| # | Testfall | Erwartetes Ergebnis |
|---|---|---|
| 1 | Happy Path | `wellen/<kuerzel>.md` existiert |
| 2 | Frontmatter | `type: Welle`, `title`, `status`, `owner` |
| 3 | Ordner-Erstanlage | Ordner + Datei entstehen |
| 4 | Ungültiger Status | `EingabeFehler`, keine Datei |
| 5 | Ungültiger owner | `EingabeFehler` |
| 6 | Leerer Titel | `EingabeFehler` |
| 7 | Kollision | `…-2.md`, erste unverändert |
| 8 | Body | `# Ziel` und `# Aufgaben` vorhanden |
| 9 | Kürzel | `Wave 1 — MVP` → `wave-1-mvp.md` |

**Beschluss A5-B2 (PM, 2026-11-15):** `FALLBACK_KUERZEL` bleibt bewusst robust — bei leerem Wellen-Slug entsteht ein Fallback-Kürzel statt `EingabeFehler`. Die Asymmetrie zu A4 (dort `EingabeFehler`) ist eine bewusste Entscheidung, kein Fehler: Der Aufgaben-Titel ist Pflichtinhalt, während die Welle mit Ersatz-Kürzel anlegbar bleiben soll. Dokumentiert in der [Technischen Spec](/projekt/technische-spec.md); kein Code-Punkt.

## A6 — Meta-Update `meta.py` (owner/Status mit Rechteprüfung)

- **user_story:** US-5, US-7 · **Priorität:** hoch · **Konfliktgruppe:** G6 · **Abhängigkeiten:** A1, A2

**Ziel:** `setzen(pfad, owner=None, status=None)` prüft die Schreibrechte-Matrix **serverseitig**: `owner` ∈ {`mensch`,`ai`}; `status` ∈ {`Klarung`,`Geschlossen`} — bei Aufgaben als `task_status: in Klärung`/`abgeschlossen` (Entscheidung R1), bei Punkten ohne `task_status` als `status`-Feld. Alles andere → `RechteFehler` (HTTP 403). Reservierte Dateien/fehlendes Frontmatter abweisen. owner+status in **einem** atomaren Schreibvorgang.

**Testfälle (TDD)**
| # | Testfall | Erwartetes Ergebnis |
|---|---|---|
| 1 | owner → ai | gesetzt, Body-SHA256 identisch |
| 2 | owner → mensch | gesetzt |
| 3 | owner ungültig | `RechteFehler`, Hash unverändert |
| 4 | Status Klarung (Aufgabe) | `task_status: in Klärung` |
| 5 | Status Geschlossen (Aufgabe) | `task_status: abgeschlossen` |
| 6 | Status Klarung (Welle) | `status: Klarung` |
| 7 | Pipeline-Status verboten (`In Arbeit`) | `RechteFehler` (403), Datei unverändert |
| 8 | Reservierte Datei | `RechteFehler` |
| 9 | Fehlendes Frontmatter | `FrontmatterFehler`, keine Änderung |
| 10 | Kombiniert | beide Felder, ein Schreibvorgang |
| 11 | „zuletzt geändert" | mtime nachher ≥ vorher |
| 12 | Pfad außerhalb | `BundlePfadFehler` |

**Doku-Vermerk A6-1 (2026-11-15, abgeschlossen 2026-11-16):** Die Belege zur Testhärtung **H1/H5/H7** stehen im Doku-Eintrag vom 2026-11-14 in [A6](/aufgaben/a6-meta.md) (Testnamen u. a. `test_kombiniert_verboten_kein_schreibvorgang`, `test_ohne_aenderung_kein_schreibvorgang`, `test_owner_wird_nicht_doppelt_geschrieben`, `test_fehlende_datei`, `test_crlf_body_bleibt_bytegleich`, `test_task_status_ziele_passen_zum_status_mapping`). Die **H-Definitionen selbst fehlen im Bundle** (nur im Commit-Text `9f42200` genannt) — eine 1:1-Zuordnung H-Punkt → Testname ist daraus nicht belegbar.

**Abschluss A41 (2026-11-16, documenter):** **nicht rekonstruierbar — bewusste Dokumentationslücke, A6-1 abgeschlossen.** Belege: Die Kennungen stehen ausschließlich im Sammel-Commit-Text `9f42200` (Bullet „test_meta.py Testhaertung (H1/H5/H7, Mutantenprobe bestanden)"); dieser Commit ändert `test_meta.py` **nicht** — die Datei kam bereits mit `17d5320` vollständig (inkl. der 6 Zusatztests) ins Repo, ein separater Härtungs-Diff existiert nicht. Der Reviewer-H-Katalog (H1–H7) wurde nie ins Bundle geschrieben; das Reviewer-Protokoll nennt nur A6-1/A6-2. 6 Zusatztests vs. 3 genannte H-Nummern erlauben keine 1:1-Zuordnung. Testbelege bleiben über Testnamen + `17d5320` dokumentiert ([A6](/aufgaben/a6-meta.md)); A6-2 ist mit A33-B6 (`ef68598`) erledigt. Details: [A41](/aufgaben/a41-a6-1-h-definitionen.md).

## A7 — Server-Gerüst & Start `server.py`

- **user_story:** US-6, US-1 · **Priorität:** hoch · **Konfliktgruppe:** G7a — **seriell zu A8, A9** · **Abhängigkeiten:** A1

**Ziel:** `create_app(bundle_root)` (App-Factory), statische Auslieferung, einheitlicher JSON-Fehlerhandler (`{error}` mit 4xx/5xx, nie HTML-Traceback), `main()` mit `BUNDLE_ROOT`/`PORT` aus env, Bindung `0.0.0.0`, Exit ≠ 0 bei belegtem Port/ungültigem `BUNDLE_ROOT`. Lokal ohne `google.colab` startbar.

**Testfälle (TDD)**
| # | Testfall | Erwartetes Ergebnis |
|---|---|---|
| 1 | Index erreichbar | 200, enthält `<html` |
| 2 | Statik | 200, `text/css` |
| 3 | 404-Format | 404 JSON mit `error` |
| 4 | 500-Format | 500 JSON `{error}`, kein `Traceback` im Body |
| 5 | Port belegt | Exit ≠ 0, stderr „belegt" |
| 6 | BUNDLE_ROOT fehlt | Exit ≠ 0, stderr nennt `BUNDLE_ROOT` |
| 7 | Bind-Adresse | `host == "0.0.0.0"` |
| 8 | Port aus env | `PORT=8123` → `port=8123` |

## A8 — Lese-API: overview / file / aufgaben / wellen

- **user_story:** US-1, US-4, US-7 · **Priorität:** hoch · **Konfliktgruppe:** G7b+G7a — **nicht parallel zu A7/A9** · **Abhängigkeiten:** A7, A1, A2

**Ziel:** `GET /api/overview` (Liste `path, typ, titel, status, owner, zuletzt_geaendert, hinweis?, welle?`), `GET /api/file?path=` (`{frontmatter, markdown, nachtraege[]}`), `GET /api/aufgaben`, `GET /api/wellen`. Sortierung `zuletzt_geaendert` absteigend, Tie-Breaker `path`.

**Akzeptanzkriterien:** Alle nicht-reservierten `.md` mit korrektem Mapping; ISO-8601-Zeitstempel; Traversal → 400 ohne Inhalte; fehlende Datei → 404; Datei ohne Frontmatter bricht nichts; `nachtraege[]` parst Markerzeilen.

**Testfälle (TDD)**
| # | Testfall | Erwartetes Ergebnis |
|---|---|---|
| 1 | Overview-Liste | 200, 3 Einträge |
| 2 | Feldschema | Keys ⊇ `path, typ, titel, status, owner, zuletzt_geaendert` |
| 3 | Status-Mapping (`in Umsetzung`) | `status == "In Arbeit"` |
| 4 | Sortierung | absteigend, Tie-Breaker path |
| 5 | Reserve ausgeschlossen | `index.md`/`log.md` nicht gelistet |
| 6 | Detaildatei | `frontmatter.type == "Task"`, `markdown` ohne FM, `nachtraege` Liste |
| 7 | Traversal | 400 `{error}`, Body ohne `root:` |
| 8 | Fehlende Datei | 404 `{error}` |
| 9 | Nur Aufgaben | nur `aufgaben/*` |
| 10 | Nur Wellen | nur `wellen/*`; leeres Verzeichnis → `[]` |
| 11 | Datei ohne FM | `typ == "unbekannt"`, 200 |
| 12 | Nachtrag-Parsing | Marker korrekt ausgelesen |

## A9 — Schreib-API: nachtrag / task / welle / meta

- **user_story:** US-2, US-3, US-4, US-5, US-7 · **Priorität:** hoch · **Konfliktgruppe:** G7c — **nach A8** · **Abhängigkeiten:** A8, A3, A4, A5, A6

**Ziel:** POST-Endpunkte gemäß Spec; Validierung vollständig **vor** dem Schreiben (kein Teilzustand), Fehler 4xx `{error}` mit korrektem Code (403 für Rechteverstöße), Pfade gegen `BUNDLE_ROOT`.

**Testfälle (TDD)**
| # | Testfall | Erwartetes Ergebnis |
|---|---|---|
| 1 | Nachtrag ok | 200, Antwort enthält Marker; Datei enthält Marker |
| 2 | Nachtrag leer | 400, Hash unverändert |
| 3 | Aufgabe ok | 200 `{path}`; in `/api/overview` mit `Offen`/`ai` |
| 4 | Aufgabe unvollständig | 400, keine neue Datei |
| 5 | Welle ok | 200 `{path}`; in `/api/wellen` |
| 6 | Welle ungültiger Status | 400 `{error}` |
| 7 | Meta owner | 200, `owner: ai` |
| 8 | Meta Status verboten (`Testing`) | 403 `{error}`, Datei unverändert |
| 9 | Meta reserviert (`index.md`) | 400/403 `{error}` |
| 10 | Traversal (alle 4 Endpunkte) | 400 `{error}` |
| 11 | JSON-Fehlerformat | `application/json`, `error` nicht leer |
| 12 | Kein Teilzustand | weder Datei noch Verzeichnis |

## A10 — Frontend-Gerüst: Navigation, Layout, Router, API-Client

- **user_story:** US-1, US-6 · **Priorität:** hoch · **Konfliktgruppe:** G8 — **Startpunkt Frontend-Kette** · **Abhängigkeiten:** keine (Moli-Test braucht A7)

**Ziel:** `index.html` mit fünf Navigationspunkten (Übersicht, Wellen, Aufgaben, Entscheidungen, Projekt mit Unterpunkten Konzept, Technische Spec, User Stories, Phasen, Log), allen Container-IDs, `<meta viewport>`, `<script type="module" src="/static/js/app.js">`; `style.css`; `api.js` (fetch-Wrapper, einheitliche Fehleranzeige); `app.js` (Hash-Router). **Alle späteren JS-Arbeiten in eigenen Modulen — `index.html` danach nicht mehr anfassen.** Kein CDN, kein Build.

**Testfälle**
| # | Testfall | Erwartetes Ergebnis |
|---|---|---|
| 1 | Navigation vorhanden (statisch) | 5 Labels + 5 Unterpunkte |
| 2 | Container-IDs | `ansicht`, `fehler`, `tabelle` u. a. vorhanden |
| 3 | Modul-Einbindung | `type="module"` + `app.js` |
| 4 | API-Wrapper | `getJson`/`postJson` exportiert |
| 5 | **Moli:** Seite lädt | 5 Navigationspunkte sichtbar |
| 6 | **Moli:** alle Punkte klickbar | Ansicht wechselt, aktiv markiert, keine Konsolenfehler |
| 7 | **Moli:** Projekt-Unterpunkte | gelistet |
| 8 | **Moli:** Serverfehler | sichtbare Fehlermeldung, keine leere Seite |

## A11 — Listenansicht mit Filtern und Klarung-Hervorhebung

- **user_story:** US-1, US-5 · **Priorität:** hoch · **Konfliktgruppe:** G9 — **nach A10** · **Abhängigkeiten:** A8, A10

**Ziel:** `liste.js` rendert Tabelle (Titel, Status, owner, zuletzt geändert) aus `/api/overview` (bzw. `/api/aufgaben`, `/api/wellen`); Dropdown-Filter Status (6 + alle) und owner (alle/mensch/ai/ohne); „Klarung"-Zeilen hervorgehoben; Leer-/Fehlerzustand; kein automatisches Ausblenden.

**Testfälle (Moli)**
| # | Szenario | Erwartetes Ergebnis |
|---|---|---|
| 1 | Spalten | Kopfzeile vollständig, Zeilenanzahl = Fixture |
| 2 | Statusfilter `Klarung` | nur Klarung-Zeilen |
| 3 | owner-Filter `mensch` | nur mensch-Zeilen |
| 4 | Kombination | Schnittmenge |
| 5 | Reset | alle Zeilen da |
| 6 | Hervorhebung | abweichende Farbe/Klasse sichtbar |
| 7 | Leerzustand | „Keine Einträge" |
| 8 | Fehlerzustand | sichtbare Meldung, keine JS-Exception |
| 9 | Aufgabenpunkt | nur Aufgaben, keine Wellen |

## A12 — Detailansicht: Markdown, Nachtrag, owner/Status-Bedienung

- **user_story:** US-2, US-5, US-7 · **Priorität:** hoch · **Konfliktgruppe:** G9 — **nach A11** · **Abhängigkeiten:** A8, A9, A10

**Ziel:** Zeilenklick → Detailansicht mit Frontmatter-Kopf und gerendertem Markdown (Minimal-Renderer, XSS-sicher via `textContent`), Formular „Nachtrag einfügen" (POST, sofortige Anzeige), owner-Umschalter, **nur** Status-Buttons `Klarung`/`Geschlossen`.

**Testfälle (Moli)**
| # | Szenario | Erwartetes Ergebnis |
|---|---|---|
| 1 | Detail öffnen | Titel, FM-Kopf, gerenderter Text |
| 2 | Nachtrag speichern | Marker sofort sichtbar |
| 3 | Persistenz | nach Reload einmalig vorhanden |
| 4 | Leerer Nachtrag | Fehlermeldung, kein Eintrag |
| 5 | owner umschalten | Anzeige wechselt, in Liste sichtbar |
| 6 | Status-Buttons | genau „Klarung" und „Geschlossen" |
| 7 | Klarung setzen | Liste zeigt `Klarung` + `mensch`, hervorgehoben |
| 8 | Geschlossen setzen | `Geschlossen`, bleibt in der Liste |
| 9 | XSS-Schutz | `<script>` als Text, keine Ausführung |
| 10 | 403-Pfad | Fehlermeldung sichtbar, Datei unverändert |

## A13 — Formulare: Aufgabe und Welle anlegen

- **user_story:** US-3, US-4 · **Priorität:** hoch · **Konfliktgruppe:** G9 — **nach A12** · **Abhängigkeiten:** A9, A10

**Ziel:** Formulare Aufgabe (Titel, Ziel, Akzeptanz mehrzeilig, Priorität, optional Welle/User Story) und Welle (Titel, Ziel, Status, owner); Erfolg zeigt Pfad + kopierbaren Kurzkontext für die KI-Übergabe; inline Validierung; Button während Request deaktiviert.

**Testfälle (Moli)**
| # | Szenario | Erwartetes Ergebnis |
|---|---|---|
| 1 | Aufgabe anlegen | Erfolg mit Pfad; Liste: Titel, `Offen`, `ai` |
| 2 | Pflichtfeld leer | Feldfehler, kein Eintrag |
| 3 | Akzeptanz mehrzeilig | 3 `- `-Einträge in der Datei |
| 4 | Kurzkontext | Titel, Pfad, Ziel sichtbar/kopierbar |
| 5 | Welle anlegen | Welle in Liste, Spalten korrekt |
| 6 | Welle ungültig | Feldfehler, kein Eintrag |
| 7 | Doppelklick | genau eine Datei |
| 8 | Wellen-Zuordnung | Zuordnung in beiden Ansichten erkennbar |

## A14 — Entscheidungen- und Projekt-Ansicht

- **user_story:** US-1 · **Priorität:** mittel · **Konfliktgruppe:** G9 — **nach A13** · **Abhängigkeiten:** A8, A10

**Ziel:** „Entscheidungen" listet Einträge aus `entscheidungen/log.md` (`## YYYY-MM-DD: Titel` → Datum + Titel, Klick → Detail). „Projekt" listet die fünf Unterpunkte und öffnet sie. **Kein neuer Server-Endpunkt** (nur `GET /api/file`).

**Testfälle (Moli)**
| # | Szenario | Erwartetes Ergebnis |
|---|---|---|
| 1 | Entscheidungen | alle Einträge mit Datum + Titel |
| 2 | Eintrag öffnen | Detail der Log-Datei |
| 3 | Projekt-Unterpunkte | 5 gelistet |
| 4 | Spec öffnen | Detail mit gerendertem Inhalt |
| 5 | Fehlende Datei | Fehlermeldung, kein leerer Screen |

## A15 — `setup.sh`/`verify.sh` um App-Verteilung erweitern

- **user_story:** US-6, US-7 · **Priorität:** mittel · **Konfliktgruppe:** G10 — parallel möglich · **Abhängigkeiten:** A1, A7, A10

**Ziel:** Neuer setup-Abschnitt „App (`app/`)" nach bestehendem Muster (`install_file`, Verzeichnisse wie `tools/` mit `cp -r` und Skip-Logik): verteilt `*.py`, `static/`, `tests/` nach `<ziel>/app/`. Ohne `--force` nie überschreiben; bestehende Abschnitte/Nummern funktional unverändert. `verify.sh` prüft zusätzlich `app/server.py`, `app/static/index.html`, `python3 -m pytest app/tests -q`. `README.md`-Tabelle um `app/` ergänzen.

**Testfälle (pytest via `subprocess`, `tmp_path`)**
| # | Testfall | Erwartetes Ergebnis |
|---|---|---|
| 1 | Erstinstallation | Exit 0; `app/server.py` u. a. vorhanden |
| 2 | Idempotenz | Datei unverändert, „übersprungen" |
| 3 | `--force` | veränderte Datei wieder Original |
| 4 | Bestandsschutz | Marker in `AGENTS.md` bleibt erhalten |
| 5 | Verify grün | Exit 0 |
| 6 | Verify rot | Exit 1, nennt `app/server.py` |
| 7 | Tests mitverteilt | `pytest tmp/app/tests -q` Exit 0 |
| 8 | Keine Regression | Abschnitte 1–8 weiterhin vorhanden |

## A16 — Colab-Startzelle `start_colab.py`

- **user_story:** US-6 · **Priorität:** hoch · **Konfliktgruppe:** G11 (README nur in Abstimmung mit A15: **A15 zuerst**) · **Abhängigkeiten:** A7

**Ziel:** Ausführbare/importierbare Startzelle: prüft/installiert `flask`, `pyyaml`; startet `server.py` als Subprozess mit `BUNDLE_ROOT=/content/pmTool/wissen`, `PORT` (Default 5000); erkennt belegten Port („läuft bereits" statt Doppelstart); ruft `google.colab.output.serve_kernel_port_as_window(port)`; ohne Colab → URL-Hinweis `http://localhost:<port>`. Kein Schreibzugriff aufs Bundle.

**Testfälle (gemockt)**
| # | Testfall | Erwartetes Ergebnis |
|---|---|---|
| 1 | Port-Freigabe | `serve_kernel_port_as_window(5000)` genau einmal |
| 2 | Subprozess-Env | `BUNDLE_ROOT == /content/pmTool/wissen`, `PORT` gesetzt |
| 3 | Ohne Colab | Exit 0, Ausgabe `http://localhost:5000` |
| 4 | Port belegt | „läuft bereits", kein `Popen` |
| 5 | Fehlende Pakete | `pip install`-Aufruf (gemockt) |
| 6 | Kein Bundle-Schreibzugriff | Tree-Hash identisch |

## A17 — End-to-End-Absicherung & Abnahmelauf

- **user_story:** US-7 (integrierend US-1…US-6) · **Priorität:** hoch · **Konfliktgruppe:** G12 · **Abhängigkeiten:** A1–A16

**Ziel:** Gesamtsuite grün, automatisierter E2E-Lauf über die JSON-API, Moli-Kernszenario auf **Test-Bundle** `/tmp/opencode/moli-bundle` (nie `/content/pmTool/wissen`).

**Testfälle**
| # | Testfall | Erwartetes Ergebnis |
|---|---|---|
| 1 | API-E2E | Overview → Nachtrag → Klarung → owner `ai` → konsistente Werte |
| 2 | Frontmatter intakt | `type`/`title` unverändert, genau 1 Nachtrag |
| 3 | Bundle unberührt | Hash von `/content/pmTool/wissen` vor/nach identisch |
| 4 | Gesamtsuite | `pytest definitions/app/tests -q` Exit 0 |
| 5 | Verify | `bash definitions/verify.sh /content` Exit 0 |
| 6 | Moli-E2E | Übersicht → Aufgabe → Nachtrag → Marker → Klarung → Liste → owner `ai`, keine Konsolenfehler |
| 7 | Reset-Fähigkeit | reproduzierbar grün |

# Reihenfolge & Abhängigkeiten

```
A1 ──┬─► A3   ├─► A4   ├─► A5   ├─► A6 (zusätzlich A2)   └─► A7 ─► A8 ─► A9
A2 ──┘                          │                              ├─► A12 (zusätzlich A10)
                                │                              └─► A14 (zusätzlich A10)
A10 ─► A11 (A8) ─► A12 ─► A13 ─► A14
A7 ─► A16        A1+A7+A10 ─► A15        alle ─► A17
```

| Takt | Backend | Frontend | Sonstiges |
|---|---|---|---|
| 1 | A1, A2 (parallel) | A10 (Gerüst, ohne Live-Test) | — |
| 2 | A3, A4, A5, A6 (parallel), A7 | — | — |
| 3 | A8 | A11 (Test nach A8) | A16, A15 (nach A10/A7) |
| 4 | A9 | A12 (Test nach A9) | — |
| 5 | — | A13, A14 | — |
| 6 | A17 | A17 (Moli) | — |

**Zwingend seriell:** `server.py` (A7→A8→A9) und `static/js/app.js` (A10→A14); A1 vor A3–A7; A2 vor A6/A8; A17 zuletzt. **Parallel möglich:** Backend-Kette ‖ Frontend-Kette (keine gemeinsamen Dateien); A15/A16 sobald Struktur steht.

**Konfliktmatrix:** `okf_bundle.py`+`conftest.py` → A1 allein · `status.py` → A2 · `nachtrag/neu_aufgabe/neu_welle/meta` → A3–A6 je exklusiv · `server.py` → A7/A8/A9 seriell · `overview.py` → A8 · `index.html`/`style.css` → A10 · `app.js` → A10–A14 seriell · `api.js` → A10 · `setup.sh`/`verify.sh` → A15 · `README.md` → A15 dann A16 · `start_colab.py` → A16 · Fixtures → A1, danach A17.

# Entscheidungen des Projektmanagers zu den Risiken

| # | Punkt | Entscheidung |
|---|---|---|
| R1 | Schreibrecht `task_status` | App darf ausschließlich `in Klärung` und `abgeschlossen` setzen (Teilmenge); alles andere 403. **Bestätigt** (siehe Entscheidungslog). |
| R2 | ID-/Slug-Konvention | ASCII-Slug aus Titel, max. 60 Zeichen, Kollision `-2`/`-3`. **Entschieden.** |
| R3 | `owner` fehlt in Bestandsdateien | Anzeige „—", Filteroption „ohne owner"; **keine** automatische Migration. |
| R4 | Overview-Umfang | Alle nicht-reservierten `.md` (`type` als `typ`), `index.md`/`log.md` ausgeschlossen. |
| R5 | Wellen-Struktur fehlt | Vom PM nachgepflegt: `wissen/wellen/index.md` angelegt, in `wissen/index.md` verlinkt. |
| R6 | Markdown-Rendering | Eigener Minimal-Renderer, `textContent`, kein CDN. |
| R7 | „zuletzt geändert" | mtime als ISO-Zeitstempel, lokal formatiert; Frontmatter-`updated` ist Ausbau. |
| R8 | Gleichzeitige Schreibzugriffe | MVP: atomares Schreiben + Re-Read, kein Locking; TOCTOU zwischen Prüfung und Schreiben (KI + App) als bekanntes Risiko dokumentiert. |
| R9 | Testisolation | **Verbindlich:** Test-Bundle unter `/tmp/opencode/moli-bundle`; `/content/pmTool/wissen` nie beschrieben (A17 prüft per Hash). |
| R10 | `feature:`-Feld | **Optional** im MVP; Feature-Dateien erst bei Feature-Beginn. |
| R11 | Port-Wahl Colab | Default 5000, **kein** automatischer Ausweichport; bei Belegung klare Meldung (`server.py`: Exit ≠ 0 „Port … ist bereits belegt"; Startzelle: „läuft bereits", kein Doppelstart). Ausweichport ist optionaler Post-MVP-Punkt. |
| R12 | `verify.sh`-Erweiterung | Neuer Abschnitt, bestehende Blöcke unverändert. |
| R13 | Datum im Marker | Serverzeit UTC, Format `YYYY-MM-DD`, als Parameter injizierbar. |
| R14 | Pakete in Startzelle | `start_colab.py` installiert `flask`/`pyyaml` bei Bedarf (keine neuen Abhängigkeiten zur Spec). |

# Welle 3: Session-Kommunikation & Koordination (A45–A51)

> Planung des `planner` (2026-12-12) aus A45–A51, [Feature Session-Kommunikation](/features/session-kommunikation.md), [Entscheidungslog](/entscheidungen/log.md) 2026-12-12 und [Welle W3](/wellen/w3.md). Ändert **keine** Aufgaben-Metadaten (`task_status`, `phase`, `freigabe`, `owner`) und keine Wellen-Freigabe.

## Grundlagen

- **Ausgangslage:** Bis zu zehn Arbeitssessions im selben Container/Verzeichnis. Koordination ausschließlich dateibasiert; Laufzeitdateien sind JSON/Lock (kein OKF-Scan), Historie im getrackten `wissen/sessions/log.md`.
- **Oberste Regel:** Keine Sperre bleibt stehen, wenn ihre Session nicht mehr existiert. Lebendigkeit = PID + Prozess-Startzeit + Boot-ID; Heartbeat nur weiches Signal.
- **Fundament:** A45 (Registry/Schema/CLI-Helfer) blockiert alles andere. Danach laufen Abgleich, Sperren, Postfach und App weitgehend auf getrennten Modulen.

**Verbindliche Testregeln für alle W3-Pakete**

- Testbefehl Quelle: `python3 -m pytest definitions/tools/tests definitions/app/tests -q`; installiert: `python3 -m pytest tools/tests app/tests -q`.
- Tests arbeiten **ausschließlich** auf `tmp_path`-Bundles; `wissen/sessions/` und `wissen/aufgaben/.sperren/` des echten Bundles werden von pytest **nie** beschrieben.
- Zeit, PID-Probe, Startzeit und Boot-ID werden **injiziert** (Parameter oder Probe-Objekt) — Tests brauchen keine echten Prozesse und keine echte Uhr.
- Nebenläufigkeit wird mit echten Subprozessen (`subprocess`/`multiprocessing`, je `tmp_path`) getestet, nicht mit Threads.
- Importstil wie im Bestand: `sys.path.insert(0, str(Path(__file__).resolve().parents[1]))`.
- Jedes Paket beginnt mit rotem Test (Red), dann Minimum-Implementierung (Green), dann Refactor; danach Spiegel `tools/` bzw. `app/` erzeugen und die Suite laufen lassen.

## Architektur-Vorgaben (Modulaufteilung & Schnittstellen)

Damit die Pakete echt parallel laufen können, wird `session.py` nicht zur Monolith-Datei. **Vorgabe:**

| Modul | Inhalt | Aufgaben |
|---|---|---|
| `definitions/tools/session.py` | CLI (argparse-Subcommands), Registry-I/O, gemeinsame Helfer | A45, Verdrahtung aller Subcommands |
| `definitions/tools/session_abgleich.py` | `ist_lebendig`, `aufraeumen`, Reaper-Lock | A46 |
| `definitions/tools/session_sperren.py` | Aufgaben- und Datei-Sperren (Claim/Release/Lease) | A47, A51 |
| `definitions/tools/session_postfach.py` | Postfach (senden/lesen/quittieren) und Übergabe | A48 |
| `definitions/tools/pruefe_sperren.py` | Commit-Barriere | A51 |

Gemeinsame Helfer aus A45, die alle Module nutzen (stabil halten):

- `bundle_root() -> Path` (Env `BUNDLE_ROOT`, sonst Projekt-/CWD-Erkennung), `jetzt() -> datetime` (UTC, injizierbar),
- `lade_registry(session_id) -> dict` (tolerant), `schreibe_registry(eintrag)` (atomar: tmp + `os.replace`),
- `log_zeile(text)` (append-only auf `wissen/sessions/log.md`),
- `sperren_verzeichnis()` / `normalisiere_pfad(pfad) -> str` (bundle-relativ, `./` und absolute Pfade unter Bundle-Root vereinheitlichen),
- `EXIT_OK=0`, `EXIT_EINGABE=2`, `EXIT_BELEGT=3`, `EXIT_KONFLIKT=4`, `EXIT_FREMDE_SPERRE=5`.

**Befehls-/Exit-Vertrag:** `start`, `heartbeat`, `ende`, `status`, `unter`, `aufraeumen`, `claim`, `release`, `datei claim`, `nachricht senden`, `postfach lesen`, `postfach quittieren`, `uebergabe schreiben`. Exit 0 = ok, 2 = Eingabe/ID/Zustellbarkeit, 3 = Aufgabe belegt, 4 = Dateikonflikt, 5 = fremde Sperre, 1 = unerwarteter Fehler (Meldung auf stderr, nie Traceback mit Pfaden/Token).

**Hinweis:** Bleibt es bei einer einzigen `session.py`, kollabiert die Parallelität: Dann gelten alle Pakete der Konfliktgruppe G-S1 strikt seriell, und nur die App-/Regel-Spuren laufen parallel.

## Aufgabenliste (TDD-Pakete)

### A45: Session-Registry und Heartbeat (Priorität hoch)

Konfliktgruppen: **G-S1** (`session.py`), **G-IGN** (`.gitignore`), **G-LOG** (`wissen/sessions/log.md`), **G-T1** (`tests/test_session.py`).

#### A45-P1: Registry-Kern, Identität, atomare I/O, OKF-Isolation

- **Priorität:** hoch · **Abhängigkeiten:** keine (Fundament aller W3-Pakete)
- **Dateien:** `definitions/tools/session.py` (neu), `definitions/tools/tests/test_session.py` (neu), `.gitignore`, `wissen/sessions/log.md` (neu, getrackt), Spiegel `tools/session.py` + `tools/tests/test_session.py`
- **Ziel:** CLI-Gerüst mit `start`/`status`, Identitätsermittlung (`OPENCODE_SESSION_ID`, `--session`, `--rolle` Default `PM`, `--verzeichnis` Default CWD), Registry-Datei `wissen/sessions/s<id>.json` mit allen zwölf Feldern, atomares Schreiben, tolerantes Lesen, `status` robust gegen kaputte Dateien. Gemeinsame Helfer (siehe Architektur) entstehen hier.
- **AK-Bezug:** AK-1, AK-2, AK-3 (start-Teil), AK-6, AK-7

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | start legt Registry an | `start --session abc --rolle PM --verzeichnis <tmp>` | `wissen/sessions/sabc.json` existiert mit `id, rolle, verzeichnis, pid, prozess_start, boot_id, gestartet, heartbeat, unter_agenten, sperren, status, markiert_loeschen`; Dateiname endet **nicht** auf `.md` |
| 2 | Prozess-Identität gesetzt | derselbe Lauf | `pid == os.getpid()`, `prozess_start` und `boot_id` nicht leer, `status == "aktiv"` |
| 3 | Fehlende Session-ID | ohne `OPENCODE_SESSION_ID` und ohne `--session` | Exit 2, stderr nennt „Session-ID", **keine** Datei |
| 4 | Atomarität | `os.replace` per monkeypatch → `OSError` | keine halbe Datei, vorherige Registry byte-identisch, definierter Exit (1) statt Traceback |
| 5 | Idempotenter start | zweiter `start` mit injizierter Zeit | `gestartet` unverändert, `heartbeat` neuer, übrige Felder erhalten, genau eine Datei |
| 6 | Kaputte Registry | ungültiges JSON in `sabc.json`, dann `status` | Exit 0, Ausgabe markiert den Eintrag als fehlerhaft, keine Exception, keine Sperrwirkung |
| 7 | Scan-Isolation | `okf_bundle.scan()` vor/nach `start` | identische Liste |
| 8 | gitignore | `git check-ignore wissen/sessions/sabc.json` bzw. `log.md` | `sabc.json` ignoriert (Exit 0), `log.md` **nicht** ignoriert (Exit 1) |

#### A45-P2: Heartbeat, Ende und Session-Log

- **Priorität:** hoch · **Abhängigkeiten:** A45-P1 · **Konfliktgruppe:** G-S1/G-LOG/G-T1
- **Dateien:** `definitions/tools/session.py`, `definitions/tools/tests/test_session.py`, `wissen/sessions/log.md`
- **Ziel:** `heartbeat` ändert ausschließlich `heartbeat` und `status: aktiv`; `ende` setzt `status: beendet` und schreibt eine Log-Zeile; Log ist append-only, Heartbeats werden nicht geloggt.
- **AK-Bezug:** AK-3, AK-5

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Heartbeat minimalistisch | Registry mit `sperren` + `unter_agenten`, dann `heartbeat` | nur `heartbeat`/`status` geändert; `sperren` und `unter_agenten` gleich |
| 2 | ende | `ende --session abc` | `status: beendet`, genau eine neue Log-Zeile |
| 3 | Heartbeat loggt nicht | Log vor/nach `heartbeat` | byte-identisch |
| 4 | Log append-only | zwei Aktionen, bestehende Zeilen | Präfix-SHA256 identisch, neue Zeilen nur angehängt |
| 5 | ende idempotent | zweites `ende` | Exit 0, keine doppelte Log-Zeile |

#### A45-P3: Unter-Agenten als Kinder der Arbeitssession

- **Priorität:** mittel · **Abhängigkeiten:** A45-P1 · **Konfliktgruppe:** G-S1/G-T1
- **Dateien:** `definitions/tools/session.py`, `definitions/tools/tests/test_session.py`
- **Ziel:** `unter <root-id> --session <kind-id> --rolle coder` trägt den Unter-Agenten in die **Eltern**-Datei ein und legt keine eigene Registry-Datei an; idempotent.
- **AK-Bezug:** AK-4

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | unter trägt ein | `unter abc --session kind1 --rolle coder` | Eltern-Datei enthält `{id: kind1, rolle: coder, seit: …}`; `skind1.json` existiert nicht |
| 2 | unter idempotent | zweiter Aufruf | genau ein Eintrag, `seit` unverändert |
| 3 | unter ohne Eltern | `unter fehlt --session kind1` | Exit 2, keine Datei |

### A46: Lebendigkeitsprüfung und Start-Abgleich (Priorität hoch)

Konfliktgruppen: **G-A** (`session_abgleich.py` + `test_session_abgleich.py`), **G-SRV** (`app/server.py`), **G-S1** (CLI-Verdrahtung).

#### A46-P1: Reine Lebendigkeitsfunktion mit injizierter Probe

- **Priorität:** hoch · **Abhängigkeiten:** A45-P1 (Registry-Felder) · **Dateien:** `definitions/tools/session_abgleich.py` (neu), `definitions/tools/tests/test_session_abgleich.py` (neu)
- **Ziel:** `ist_lebendig(eintrag, probe, jetzt) -> bool` ist rein: `probe` liefert `pid_existiert`, `prozess_start`, `boot_id`. Keine echten Prozesse/Dateien in der Funktion.
- **AK-Bezug:** AK-1, AK-2, AK-5, AK-6

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | alter Heartbeat, lebt | Probe (PID da, Startzeit gleich, Boot-ID gleich), Heartbeat 2 h alt | `True` |
| 2 | PID fehlt | `pid_existiert=False` | `False` |
| 3 | Startzeit weicht ab | `prozess_start` anders (PID-Reuse) | `False` |
| 4 | Boot-ID weicht ab | `boot_id` anders (Container-Neustart) | `False` |
| 5 | frischer Heartbeat täuscht nicht | Heartbeat jetzt, `pid_existiert=False` | `False` |
| 6 | Reinheit | `os.kill`/Dateizugriff per monkeypatch verboten | kein Zugriff; `jetzt` wird injiziert |

#### A46-P2: Aufräumen mit Sperr-Freigabe und Log

- **Priorität:** hoch · **Abhängigkeiten:** A45-P1/P2, A46-P1, A47-P1 (Sperrformat; bis dahin generischer Sperrpfad) · **Dateien:** `session_abgleich.py`, `test_session_abgleich.py`
- **Ziel:** `aufraeumen` markiert tote Sessions als `verwaist`, gibt alle Aufgaben- und Datei-Sperren ihres Halters frei, loggt je Freigabe und entfernt danach die Registry-Datei; idempotent und absturzsicher.
- **AK-Bezug:** AK-3, AK-8

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | tote Session räumt auf | tote Session mit Aufgaben- und Datei-Sperre | beide Sperrdateien weg, Registry-Datei weg, zwei Log-Zeilen |
| 2 | lebende bleibt | lebende Session mit Sperre | Sperre + Registry unverändert, keine Log-Zeile |
| 3 | idempotent | zweiter Lauf | keine Änderung, keine doppelten Log-Zeilen |
| 4 | Abbruch mittendrin | Freigabe einer Sperre wirft, nächster Lauf | nächster Lauf räumt Rest, keine Doppel-Logs |

#### A46-P3: Nebenläufiger Abgleich (`aufraeumen.lock`)

- **Priorität:** hoch · **Abhängigkeiten:** A46-P2 · **Dateien:** `session_abgleich.py`, `test_session_abgleich.py`
- **Ziel:** `aufraeumen.lock` per `O_EXCL` + Lease; genau ein Abgleich arbeitet, der andere endet sauber (Exit 0, „läuft bereits"); verwaistes Reaper-Lock wird erst nach Lebendigkeitsprüfung übernommen und geloggt.
- **AK-Bezug:** AK-7, AK-9

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | zwei parallele Läufe | zwei Subprozesse | beide Exit 0, genau einer arbeitet, einer meldet „läuft bereits", genau ein Log-Satz, keine Doppel-Freigabe |
| 2 | verwaistes Reaper-Lock (tot) | Lock mit toter PID/Startzeit | wird übernommen, Log-Zeile |
| 3 | Reaper-Lock lebt | lebende PID | wird nicht übernommen, Exit 0 |
| 4 | Lease abgelaufen, Halter tot | Lock älter als Lease | Übernahme mit Log |

#### A46-P4: Automatik bei `start` und periodisch im Server

- **Priorität:** hoch · **Abhängigkeiten:** A46-P2/P3 · **Konfliktgruppe:** G-SRV · **Dateien:** `definitions/tools/session.py`, `session_abgleich.py`, `definitions/app/server.py`, zugehörige App-Tests
- **Ziel:** `start` ruft vor der Registrierung den Abgleich auf; der Server ruft ihn periodisch (Default 60 s, `SESSION_ABGLEICH_INTERVALL` überschreibbar, best effort, unter `PYTEST_CURRENT_TEST`/`--dry-run` nicht).
- **AK-Bezug:** AK-4

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | start-Reihenfolge | Mock auf `aufraeumen` und Registrierung | `aufraeumen` vor Registry-Schreiben |
| 2 | Intervall konfigurierbar | `SESSION_ABGLEICH_INTERVALL=5` | 5 s; Default 60 s |
| 3 | best effort | `aufraeumen` wirft | Server startet, Warnung, kein Abbruch |
| 4 | Testschutz | `PYTEST_CURRENT_TEST` gesetzt | kein Hintergrundaufruf |
| 5 | dry-run | `start --dry-run` | kein Aufräumen |

#### A46-P5: Abgleich vor jedem Claim

- **Priorität:** hoch · **Abhängigkeiten:** A47-P1, A46-P2 · **Konfliktgruppe:** G-S1 · **Dateien:** `session.py` (Verdrahtung), `session_sperren.py`, `test_claim.py`
- **Ziel:** `claim` prüft zuerst die Session-ID, ruft dann `aufraeumen` und erst danach die Sperrprüfung auf.
- **AK-Bezug:** AK-4

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | claim-Reihenfolge | Mock dokumentiert Aufrufe | `aufraeumen` vor Sperrprüfung/`O_EXCL` |
| 2 | claim ohne Session-ID | kein `--session`, kein Env | Exit 2, kein Aufräumen, keine Sperre |

### A47: Aufgaben-Claim und Release (Priorität hoch)

Konfliktgruppen: **G-C** (`session_sperren.py` + `test_claim.py`), **G-S1** (Verdrahtung), **G-IGN**.

#### A47-P1: Atomarer Claim, Felder, Belegt-Meldung, Lease-Erneuerung

- **Priorität:** hoch · **Abhängigkeiten:** A45-P1 · **Dateien:** `definitions/tools/session_sperren.py` (neu), `definitions/tools/tests/test_claim.py` (neu)
- **Ziel:** `claim <aufgabe>` legt `wissen/aufgaben/.sperren/<aufgabe>.lock` per `O_EXCL` an (JSON mit `aufgabe, halter, rolle, unter_agenten, seit, erneuert, ttl_sekunden, dateien`), aktualisiert die Registry-Sperrliste, meldet Belegung mit Exit 3 und erneuert per `--erneuern` nur `erneuert`.
- **AK-Bezug:** AK-1, AK-2, AK-3 (Lease-Teil)

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | freier Claim | | Exit 0, Lock-Datei mit allen Feldern, Registry-`sperren` enthält die Aufgabe |
| 2 | belegt | zweiter Claim | Exit 3, Meldung mit Halter, Heartbeat-Alter, Dateien; Lock byte-identisch |
| 3 | kein Prüf-/Anlege-Fenster | `os.open` per monkeypatch beobachtet | Flags enthalten `O_CREAT|O_EXCL`, kein separates `exists()`-Gate |
| 4 | erneuern | `claim x --erneuern` | nur `erneuert` geändert, `seit`/`halter` gleich |
| 5 | ohne Session-ID | | Exit 2, keine Lock-Datei |

#### A47-P2: TTL, Lebendigkeit und nie stilles Brechen

- **Priorität:** hoch · **Abhängigkeiten:** A46-P2, A47-P1 · **Dateien:** `session_sperren.py`, `test_claim.py`
- **Ziel:** Eine abgelaufene TTL gibt die Sperre **nicht** automatisch frei; erst der Abgleich entscheidet anhand der Lebendigkeit des Halters.
- **AK-Bezug:** AK-3

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | TTL abgelaufen, Halter lebt | injizierte Probe lebendig | Claim Exit 3, Lock bleibt |
| 2 | TTL abgelaufen, Halter tot | Probe tot, Abgleich läuft | Abgleich gibt frei, neuer Claim Exit 0 |
| 3 | ohne Abgleich | TTL abgelaufen, kein Abgleich | Lock bleibt (kein stilles Brechen) |

#### A47-P3: Datei-Überschneidung erkennen

- **Priorität:** hoch · **Abhängigkeiten:** A47-P1 · **Dateien:** `session_sperren.py`, `test_claim.py`
- **Ziel:** Betroffene Dateien aus `# Betroffene Dateien` (Fallback `dateien:` im Frontmatter) lesen, normalisieren und gegen gehaltene Sperren prüfen; bei Konflikt Exit 4 mit Konfliktliste.
- **AK-Bezug:** AK-4

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Konflikt normalisiert | A hält `definitions/app/static/js/liste.js`, B nennt `./definitions/app/static/js/liste.js` | Exit 4, Konfliktliste enthält den normalisierten Pfad |
| 2 | absoluter Pfad unter Bundle-Root | `/content/pmTool/definitions/...` | gleicher Konflikt |
| 3 | disjunkt | zwei Aufgaben mit verschiedenen Dateien | beide Claims Exit 0 |
| 4 | Frontmatter-Fallback | kein Abschnitt, `dateien: [...]` | Dateien werden erkannt |
| 5 | leere Dateiliste | Aufgabe ohne Dateien | kein Konflikt, Claim erlaubt |

#### A47-P4: Verleih an Unter-Agenten und Release

- **Priorität:** hoch · **Abhängigkeiten:** A47-P1 · **Dateien:** `session_sperren.py`, `test_claim.py`
- **Ziel:** `--unter coder` ergänzt `unter_agenten`, Halter bleibt die Arbeitssession; nur der Halter (oder Abgleich/Menschen-Kanal) darf `release`; Release löscht Lock, leert Registry-Sperrliste und loggt Dauer/Ergebnis/Unter-Agenten.
- **AK-Bezug:** AK-5, AK-6

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Verleih | `claim x --unter coder` | `halter` unverändert, `unter_agenten` enthält `coder` |
| 2 | Release fremd | andere Session ruft `release` | Exit 5, Lock bleibt |
| 3 | Release Halter | | Lock weg, Registry-Sperrliste leer, genau eine Log-Zeile mit Dauer/Ergebnis/Unter-Agenten |

#### A47-P5: Nebenläufigkeit und Isolation

- **Priorität:** hoch · **Abhängigkeiten:** A47-P1–P4 · **Dateien:** `session_sperren.py`, `test_claim.py`, `.gitignore`
- **Ziel:** Zwei echte Prozesse claimen dieselbe Aufgabe: genau einer gewinnt. Scan bleibt unverändert, Lock wird ignoriert.
- **AK-Bezug:** AK-7, AK-8

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Scan/gitignore | `okf_bundle.scan()` vor/nach Claim; `git check-ignore` | Scan identisch, Lock ignoriert |
| 2 | parallel | zwei Subprozesse auf dieselbe Aufgabe | genau ein Exit 0, ein Exit 3, Lock konsistent (kein halber Zustand) |

### A48: Session-Postfach und Übergabe (Priorität mittel)

Konfliktgruppen: **G-P** (`session_postfach.py` + `test_postfach.py`), **G-S1**, **G-IGN**.

#### A48-P1: Nachricht senden (atomar, eindeutig)

- **Priorität:** mittel · **Abhängigkeiten:** A45-P1 · **Dateien:** `definitions/tools/session_postfach.py` (neu), `definitions/tools/tests/test_postfach.py` (neu)
- **Ziel:** `nachricht senden --an <id> --text …` legt atomar `<zeitstempel>-<von>.json` in `wissen/sessions/<id>/inbox/` an (Felder `von, an, zeit, text, betreff`), nie überschreibend.
- **AK-Bezug:** AK-1

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Senden | | genau eine JSON-Datei beim Empfänger, alle Felder |
| 2 | gleiche Sekunde | zwei Sendungen mit injizierter gleicher Zeit | zwei Dateien, keine überschrieben (Suffix/Zähler, `O_EXCL`) |
| 3 | unbekannter Empfänger | `--an fehlt` | Exit 2, nichts geschrieben **oder** `unzustellbar`-Log (nie still verschluckt) |

#### A48-P2: Lesen und Quittieren

- **Priorität:** mittel · **Abhängigkeiten:** A48-P1 · **Dateien:** `session_postfach.py`, `test_postfach.py`
- **Ziel:** `postfach lesen` listet ungelesene Nachrichten chronologisch; `postfach quittieren <datei>` verschiebt nach `gelesen/` (idempotent).
- **AK-Bezug:** AK-2, AK-3

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | chronologisch | drei Nachrichten mit gemischten Namen | nach `zeit` sortiert |
| 2 | quittieren | | Datei in `gelesen/`, nicht mehr ungelesen |
| 3 | doppelt quittieren | | Exit 0, keine Änderung |
| 4 | ohne Quittung | lesen | bleibt ungelesen |

#### A48-P3: Übergabe-Abschnitt schreiben

- **Priorität:** mittel · **Abhängigkeiten:** A45-P1 · **Dateien:** `session_postfach.py`, `test_postfach.py`, `wissen/aufgaben/*.md` (nur im Betrieb)
- **Ziel:** `uebergabe schreiben <aufgabe>` erzeugt/aktualisiert `# Übergabe` mit **Stand**, **Nächster Schritt**, **Offene Fragen**, **Belege**; fehlt ein Pflichtfeld → Exit 2 ohne Änderung.
- **AK-Bezug:** AK-4

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | vollständig | alle vier Felder | Abschnitt korrekt, übrige Abschnitte byte-identisch |
| 2 | fehlendes Feld | z. B. ohne Belege | Exit 2, Datei unverändert |
| 3 | aktualisieren | bestehender Abschnitt | ersetzt, nicht doppelt |
| 4 | zweimal schreiben | | genau ein `# Übergabe` |

#### A48-P4: Postfach-Aufräumen und Isolation

- **Priorität:** mittel · **Abhängigkeiten:** A46-P2, A48-P1 · **Dateien:** `session_postfach.py`, `session_abgleich.py`, `test_postfach.py`, `.gitignore`
- **Ziel:** Beim Entfernen einer Session wird ihr Postfach archiviert/gelöscht; Postfach-Dateien sind gitignored und ändern den Scan nicht.
- **AK-Bezug:** AK-5

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Scan/gitignore | | Scan unverändert, Postfach ignoriert, `log.md` nicht |
| 2 | entfernte Session | Aufräumen mit vorhandenem Postfach | Postfach archiviert/entfernt, keine verwaisten Ordner |

### A49: App-Reiter Sessions mit Lösch-Markierung (Priorität mittel)

Konfliktgruppen: **G-SRV** (`server.py`), **G-UI1** (`app.js`), **G-UI2** (`sessions.js`), **G-UI3** (`detail.js` nur A50).

#### A49-P1: Lese-API `GET /api/sessions`

- **Priorität:** mittel · **Abhängigkeiten:** A45-P1, A46-P1, A47-P1 · **Dateien:** `definitions/app/sessions_api.py` (neu, falls getrennt), `definitions/app/server.py`, `definitions/app/tests/test_sessions_api.py` (neu)
- **Ziel:** Liefert je Arbeitssession `id, rolle, verzeichnis, heartbeat, heartbeat_alter, status, unter_agenten, gehaltene_sperren, markiert_loeschen`; kaputte Dateien erzeugen keinen 500er.
- **AK-Bezug:** AK-1

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | zwei Einträge | GET | 200, sortierte Liste, alle Felder, `heartbeat_alter` plausibel (injizierte Zeit) |
| 2 | kaputte JSON-Datei | | 200, Eintrag mit Hinweis statt 500er |
| 3 | leere Registry | | 200, `[]` |

#### A49-P2: Menschen-Kanal `POST /api/session/loeschen-markieren`

- **Priorität:** mittel · **Abhängigkeiten:** A49-P1, A46-P1 · **Dateien:** `server.py`, `sessions_api.py`, `test_sessions_api.py`
- **Ziel:** Setzt/entfernt `markiert_loeschen` (mit Zeit und Herkunft `mensch`), fragt bei lebender Session nach (`lebt: true`, erst `bestaetigen: true` markiert). Kein KI-Endpunkt.
- **AK-Bezug:** AK-2, AK-3

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | tote Session markieren | POST | `markiert_loeschen: true`, Zeit + Herkunft `mensch`, Log-Zeile |
| 2 | lebende ohne Bestätigung | | `lebt: true`, Datei unverändert |
| 3 | lebende mit `bestaetigen: true` | | markiert |
| 4 | `entfernen: true` | | Markierung weg |
| 5 | KI-Weg | `POST /api/meta` o. ä. | 403 |

#### A49-P3: UI-Reiter „Sessions"

- **Priorität:** mittel · **Abhängigkeiten:** A49-P2 · **Dateien:** `definitions/app/static/js/sessions.js` (neu), `definitions/app/static/js/app.js`, ggf. `style.css`, `definitions/app/tests/test_sessions_ui.py` (neu)
- **Ziel:** Neuer Navigationspunkt über den Hash-Router, Tabelle `Session | Rolle | Verzeichnis | Heartbeat | Status | Sperren | Aktion`, Leer-/Fehlerzustand, Bestätigungsdialog, sichtbare Markierung. **`index.html` bleibt unverändert** (A10-Vertrag).
- **AK-Bezug:** AK-4, AK-5, AK-6

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | DOM-Tabelle | DOM-Harness | alle Spalten, Aktion nur bei nicht beendeten Sessions |
| 2 | Bestätigungsdialog | lebende Session | Dialog erscheint, erst Bestätigung sendet POST |
| 3 | XSS-sicher | Text `<script>alert(1)</script>` | als Text sichtbar, keine Ausführung |
| 4 | Router | Klick „Sessions" | Ansicht wechselt, aktive Navigation, `index.html` unverändert |

**Moli-Szenarien (tester):** S1 Liste mit zwei Sessions · S2 Markieren einer toten Session · S3 Warnung + Bestätigung bei lebender Session · S4 Markierung entfernen · S5 Fehlerzustand (API kaputt). Test-Bundle `/tmp/opencode/moli-bundle`, nie `/content/pmTool/wissen`.

### A50: Sperr-Durchsetzung und Session-Regeln (Priorität hoch)

Konfliktgruppen: **G-SRV**, **G-RULE** (`AGENTS.md` + `definitions/AGENTS.md`), **G-START** (`start.sh`), **G-DOC** (`README.md`), **G-UI3** (`detail.js`).

#### A50-P1: API-Durchsetzung für Session-Aufrufer

- **Priorität:** hoch · **Abhängigkeiten:** A47-P4, A49-P2 · **Dateien:** `definitions/app/server.py`, `definitions/app/tests/test_sperr_durchsetzung.py` (neu), ggf. `static/js/detail.js`
- **Ziel:** Schreib-Endpunkte (`/api/task`, `/api/nachtrag`, `/api/meta`, `/api/welle`) prüfen Sperren **nur** bei `X-Session-Id`: frei/eigener Halter → erlaubt, fremder Halter → 409 mit Halter und Dateien. Ohne Kopf bleibt es erlaubt (menschliche App), UI zeigt bei gesperrten Aufgaben eine Warnung.
- **AK-Bezug:** AK-1, AK-5

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | fremde Halterin | POST `/api/meta` mit `X-Session-Id` | 409, Meldung mit Halter, Datei unverändert |
| 2 | Halterin selbst | | 200 |
| 3 | ohne Kopf (Mensch) | | 200, kein 409 |
| 4 | Aufgabe ohne Sperre | mit Session-Kopf | 200 |
| 5 | alle vier Endpunkte | parametrisiert | gleiches Verhalten |
| 6 | UI-Warnung | DOM-Test Detail, gesperrte Aufgabe | Warnhinweis mit Halter sichtbar |

#### A50-P2: Verbindliche Regeln in beiden `AGENTS.md`

- **Priorität:** hoch · **Abhängigkeiten:** A47-P1, A48-P1 · **Dateien:** `AGENTS.md`, `definitions/AGENTS.md`, `definitions/app/tests/test_agents_regel_session.py` (neu)
- **Ziel:** Beide Dateien enthalten byte-identisch den Abschnitt „Session-Koordination": Start-Abgleich, Claim vor jeder Beauftragung, Halter = Arbeitssession (Unter-Agenten verliehen), Postfach bei jedem Rundenwechsel, Release nach Abschluss, fremde Sperren nie brechen (nur Abgleich/Menschen-Kanal), Reiter „Sessions".
- **AK-Bezug:** AK-2, AK-5

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Abschnitt vorhanden | beide Dateien | enthalten „Session-Koordination" |
| 2 | byte-identisch | sha256 beider Dateien | gleich |
| 3 | Inhalt vollständig | Regex-Checkliste | Claim, Postfach, Release, nie brechen, Reiter treffen zu |

#### A50-P3: Start-Abgleich und Doku

- **Priorität:** mittel · **Abhängigkeiten:** A46-P2 · **Dateien:** `start.sh`, `definitions/app/tests/test_start_skript.py`, `README.md`, `definitions/README.md`
- **Ziel:** `start.sh` ruft beim Start `session.py aufraeumen` auf (best effort, `--dry-run`/`PYTEST_CURRENT_TEST`-Schutz); README beschreibt Sperr-Semantik, Lease, Menschen-Kanal und Postfach.
- **AK-Bezug:** AK-3, AK-4, AK-5

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | start.sh ruft auf | Stub-Lauf | `session.py aufraeumen` aufgerufen |
| 2 | dry-run | `--dry-run` | nicht aufgerufen |
| 3 | Testschutz | `PYTEST_CURRENT_TEST` | nicht aufgerufen |
| 4 | best effort | Abgleich Exit 1 | Start läuft weiter, Warnung |
| 5 | Doku | README-Inhalt | Sperr-Semantik, Lease, Menschen-Kanal, Postfach beschrieben |

### A51: Datei-Locks und harte Durchsetzung (Priorität niedrig, Ausbaustufe)

Konfliktgruppen: **G-C**, **G-HOOK** (`git-hooks/pre-commit`, `pruefe_sperren.py`), **G-IGN**.

#### A51-P1: Datei-Claim

- **Priorität:** niedrig · **Abhängigkeiten:** A47-P5 · **Dateien:** `session_sperren.py`, `definitions/tools/tests/test_datei_locks.py` (neu)
- **AK-Bezug:** AK-1

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | erster Datei-Claim | `datei claim <pfad>` | Exit 0, Datei `.sperren/dateien/<sha256(normalisiert)>.json` mit Halter, Aufgabe, Lease |
| 2 | zweiter durch andere Session | | Exit 4, Meldung mit Halter und Aufgabe |
| 3 | Normalisierung | `./x` vs. `x` | dieselbe Sperre |

#### A51-P2: Kopplung Aufgabe → Dateien (atomar) und Release

- **Priorität:** niedrig · **Abhängigkeiten:** A51-P1 · **Dateien:** `session_sperren.py`, `test_datei_locks.py`
- **AK-Bezug:** AK-2

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Kopplung | Aufgabe mit drei Dateien | alle drei gesperrt |
| 2 | Teilkonflikt | eine Datei fremd gesperrt | Exit 4, **keine** der drei gesperrt (Rollback) |
| 3 | Release | Aufgabe freigeben | alle drei Datei-Sperren frei |

#### A51-P3: Reaper für tote Datei-Sperren

- **Priorität:** niedrig · **Abhängigkeiten:** A46-P2, A51-P1 · **Dateien:** `session_abgleich.py`, `test_datei_locks.py`
- **AK-Bezug:** AK-4

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | tote Halterin | Abgleich | Datei-Sperren frei, Log-Zeile |
| 2 | lebende Halterin | | Sperre bleibt |

#### A51-P4: Commit-Barriere

- **Priorität:** niedrig · **Abhängigkeiten:** A51-P2, A50-P1 · **Dateien:** `definitions/tools/pruefe_sperren.py` (neu), `definitions/git-hooks/pre-commit` (neu), `test_datei_locks.py`
- **AK-Bezug:** AK-3

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | fremd gesperrt | Commit mit fremd gesperrter Datei | Hook Exit ≠ 0, klare Meldung |
| 2 | eigene/freie Datei | | Hook Exit 0 |
| 3 | `--force` | mit Vermerk | Exit 0, Vermerk im Commit-Text/Log |

## Reihenfolge & Abhängigkeiten

```
A45-P1 ─┬─► A45-P2 ─► A45-P3
        ├─► A46-P1 ─► A46-P2 ─┬─► A46-P3 ─► A46-P4 (server.py)
        │                     ├─► A47-P2
        │                     └─► A48-P4 / A50-P3
        ├─► A47-P1 ─┬─► A46-P5
        │            ├─► A47-P2 ─► A47-P3 ─► A47-P4 ─► A47-P5 ─► A51-P1 ─► A51-P2 ─► A51-P3/P4
        │            ├─► A49-P1 ─► A49-P2 ─► A49-P3 / A50-P1
        │            └─► A50-P2
        └─► A48-P1 ─► A48-P2 ─► A48-P3
```

| Takt | G-S1 Kern (`session.py`) | G-A Abgleich | G-C Sperren | G-P Postfach | G-APP App/Server | G-D Regeln/Doku |
|---|---|---|---|---|---|---|
| 1 | A45-P1 | — | — | — | — | — |
| 2 | A45-P2 | A46-P1 | A47-P1 | A48-P1 | — | — |
| 3 | A45-P3 | A46-P2 | A47-P3 | A48-P2 | — | A50-P2 (Text) |
| 4 | — | A46-P3 | A47-P2 | A48-P3 | A46-P4 | — |
| 5 | — | A46-P5 | A47-P4 | A48-P4 | A49-P1 | A50-P3 |
| 6 | — | — | A47-P5 | — | A49-P2 | — |
| 7 | — | — | A51-P1* | — | A49-P3 | — |
| 8 | — | — | A51-P2* | — | A50-P1 | — |
| 9 | — | — | A51-P3/P4* | — | — | — |

\* nur falls A51 in dieser Welle mitgezogen wird (siehe Empfehlung).

**Zwingend seriell**

- A45-P1 vor **allem** anderen (Registry-Schema und gemeinsame Helfer).
- Innerhalb `session.py` (G-S1): A45-P1 → A45-P2 → A45-P3 sowie jede CLI-Verdrahtung (A46-P5, A47-P1…P5, A48-P1…P4, A51-P1…P4) nacheinander.
- `server.py` (G-SRV): A46-P4 → A49-P1 → A49-P2 → A50-P1.
- A46-P2 vor A47-P2, A46-P4, A48-P4, A50-P3, A51-P3.
- A47-P1 vor A46-P5, A47-P2…P5, A49-P1, A50-P1, A51-\*.
- A49-P2 vor A50-P1; A47-P5 vor A51-\*; A50-P1 vor A51-P4.

**Parallel möglich** (bei umgesetzter Modulaufteilung): Kern ‖ Abgleich ‖ Sperren ‖ Postfach ‖ App ‖ Regeln/Doku, solange die obigen Dateien nicht geteilt werden. Ohne Modulaufteilung kollabiert alles außer der App-/Regel-Spur zu einer Kette.

## Konfliktmatrix

| Gruppe | Dateien | Pakete (strikt nacheinander) |
|---|---|---|
| G-S1 | `definitions/tools/session.py`, `tools/session.py` | A45-P1…P3, A46-P5, A47-P1…P5, A48-P1…P4, A51-P1…P4 (Verdrahtung) |
| G-T1 | `definitions/tools/tests/test_session.py` | A45-P1…P3 |
| G-A | `session_abgleich.py`, `tests/test_session_abgleich.py` | A46-P1…P4, A51-P3 |
| G-C | `session_sperren.py`, `tests/test_claim.py`, `tests/test_datei_locks.py` | A47-P1…P5, A51-P1…P4 |
| G-P | `session_postfach.py`, `tests/test_postfach.py` | A48-P1…P4 |
| G-SRV | `definitions/app/server.py` | A46-P4, A49-P1, A49-P2, A50-P1 |
| G-UI1 | `definitions/app/static/js/app.js` | A49-P3 |
| G-UI2 | `definitions/app/static/js/sessions.js` | A49-P3 |
| G-UI3 | `definitions/app/static/js/detail.js` | A50-P1 |
| G-RULE | `AGENTS.md`, `definitions/AGENTS.md` | A50-P2 (byte-identisch in einem Schritt) |
| G-START | `start.sh` | A50-P3 |
| G-DOC | `README.md`, `definitions/README.md` | A50-P3 |
| G-IGN | `.gitignore` | A45-P1 zuerst, danach nur ergänzende Zeilen durch A47-P5/A48-P4/A51-P4 |
| G-LOG | `wissen/sessions/log.md` | A45-P1 legt an; danach append-only (kein Parallelkonflikt, aber gemeinsame Datei) |
| G-HOOK | `definitions/git-hooks/pre-commit`, `pruefe_sperren.py` | A51-P4 |

## Risiken & Grenzen

| # | Risiko | Wirkung | Gegenmaßnahme |
|---|---|---|---|
| R-W3-1 | Alles in einer `session.py` | Keine echte Parallelität, ständige Konflikte | Modulaufteilung (Architektur-Vorgaben); sonst bewusst seriell planen |
| R-W3-2 | PID/Startzeit/Boot-ID nicht überall lesbar (Colab, Namespaces, Rechte) | Lebendigkeit falsch „tot" → fremde Sperre weg | Probe injizierbar; im Zweifel konservativ „lebt" (nie blind brechen), Eskalation über Menschen-Kanal A49 |
| R-W3-3 | Uhr-/NTP-Sprünge, Heartbeat-Verzögerung | TTL falsch eingeschätzt | TTL nur weich; Lebendigkeit nie am Heartbeat allein; Tests mit injizierter Zeit |
| R-W3-4 | Race Abgleich ↔ Claim (Freigabe während Claim) | Doppelvergabe oder verlorene Sperre | `aufraeumen.lock` + Claim unter Lock; Subprozess-Tests (A46-P3, A47-P5) |
| R-W3-5 | `.gitignore` zu breit | `log.md` würde ignoriert und Historie ginge verloren | Enges Muster für Laufzeitdateien; T8 prüft `log.md` explizit |
| R-W3-6 | OKF-Scan bricht durch neue Dateien | Bestehende Ansichten kaputt | Konsequent JSON/Lock, je Paket ein Scan-Vergleichstest |
| R-W3-7 | App-Sicherheit (XSS, Path-Traversal über Session-IDs, Lösch-Markierung durch KI) | Fremde Manipulation | IDs validieren, `textContent`, Markierung nur Menschen-Kanal (403-Test) |
| R-W3-8 | `server.py` von A46/A49/A50 geteilt | Merge-Konflikte, kaputte Routen | Strikt seriell G-SRV, je Paket Tests grün |
| R-W3-9 | `start.sh`-Abgleich blockiert Start | Kein Serverstart nach Neustart | Best effort, Exit ignoriert, `--dry-run`/`PYTEST_CURRENT_TEST`-Schutz |
| R-W3-10 | Globaler `pre-commit`-Hook blockiert alle Sessions | Arbeit steht still, wenn eine Sperre hängt | Erst nach bewährtem A46; `--force` nur über Menschen-Kanal; A51 zurückstellen |
| R-W3-11 | Tests schreiben ins echte Bundle | Datenverlust | Ausschließlich `tmp_path`; A17-Muster (Hash vor/nach) übernehmen |
| R-W3-12 | Zehn Sessions erzeugen viele Registry-Dateien | Unübersichtlichkeit, langsame Scans | JSON kleiner Dateien, `status`/A49 filtern; Aufräumen entfernt tote Einträge |

## Empfehlung zu A51

**A51 in dieser Welle zurückstellen.** Begründung: A51 ist laut Aufgabe ausdrücklich Ausbaustufe (`priority: niedrig`), setzt A45–A50 vollständig voraus und bringt als einziger Teil eine **globale** Commit-Barriere, die bei einer hängenden Sperre alle Sessions blockiert (R-W3-10). Der Nutzen (feingranulare Datei-Sperren) entsteht erst, wenn sich die groben Aufgaben-Sperren aus A47 im Mehr-Session-Betrieb bewährt haben.

**Empfehlung:** Welle 3 mit A45–A50 abschließen und abnehmen; A51 danach als eigene Ausbaustufe entscheiden. Falls doch benötigt, zuerst nur A51-P1/P2 (Datei-Claims + Kopplung) umsetzen und den Commit-Hook A51-P4 erst nach einer Beobachtungsphase freigeben.
