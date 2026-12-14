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
| R1 | Schreibrecht `task_status` | App darf `in Klärung`, `abgeschlossen` und `offen` setzen (Teilmenge; bei `offen` zusätzlich `phase: 2 Planung`); alles andere 403. **Bestätigt, 2026-12-13 um `offen` erweitert** (siehe Entscheidungslog). |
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

> **Stand 2026-12-13:** Der Split in `session_sperren.py`/`session_postfach.py` wurde in A47/A48 nicht umgesetzt – Claim/Release samt Sperr-Helfern und Postfach liegen in `session.py`. A51 erweitert daher ebenfalls `session.py`; ein späterer Split wäre eine eigene Aufgabe (siehe A51-Abschnitt).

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
- **Nachtrag 2026-12-14 (Umsetzung):** `/api/welle` kann konstruktionsbedingt **kein** 409 liefern — eine neue Welle existiert nie als gesperrte Datei, und `_freier_pfad` verhindert Überschreiben. Der Endpunkt bleibt mit `X-Session-Id`-Guard abgesichert (Defense-in-Depth), Testfall 5 deckt daher die drei blockierbaren Endpunkte ab.

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | fremde Halterin | POST `/api/meta` mit `X-Session-Id` | 409, Meldung mit Halter, Datei unverändert |
| 2 | Halterin selbst | | 200 |
| 3 | ohne Kopf (Mensch) | | 200, kein 409 |
| 4 | Aufgabe ohne Sperre | mit Session-Kopf | 200 |
| 5 | blockierbare Endpunkte (`/api/task`, `/api/nachtrag`, `/api/meta`) | parametrisiert | gleiches Verhalten |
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

**Ausgangslage (Abgleich mit dem Code-Stand, 2026-12-13):**

- **Freigabe:** Aufgabe A51 und Welle 3 tragen `freigabe: true` – beide Gates sind erfüllt. Die Wartezeit ist rein technisch (Abhängigkeit), kein Freigabe-Gate.
- **Umsetzung erst nach dem A50-Merge:** Die Projektleitung hat angeordnet, dass die **gesamte** A51-Umsetzung erst nach dem Merge von A50 startet (Entscheidungslog 2026-12-13). Grund (Entscheidungslog): A51-P4 hängt an A50-P1; A50 und A51 ändern dieselben heißen Dateien (`session.py`, `session_abgleich.py` durch A50-F7/A51-P3, laut Entscheidungslog auch `server.py` und `README.md`). A50 ist in Arbeit (Worktree `a50-regeln`, u. a. F4/F5/F7 umgesetzt); **A50-P1 ist noch nicht umgesetzt**. P1 wäre technisch startklar (A47-P5 abgeschlossen), wird aber nach dieser Anordnung ebenfalls erst nach dem A50-Merge begonnen. Planung und Doku laufen vorab.
- **Kein Modul-Split:** `session_sperren.py` existiert nicht. A47 hat Claim/Release samt Sperr-Helfern direkt in `definitions/tools/session.py` umgesetzt (A47 „Betroffene Dateien": `session.py` erweitern), Postfach (A48) ebenfalls; der Abgleich liegt in `session_abgleich.py`. Ein beschlossener Split ist nicht dokumentiert – A51 erweitert daher `session.py`. Ein späterer Split wäre eine eigene Aufgabe/Entscheidung, nicht Teil von A51.
- **Sperr-Ablage:** `wissen/aufgaben/.sperren/` ist bereits in `.gitignore` erfasst (A47); Datei-Sperren unter `…/.sperren/dateien/` brauchen keine neue Zeile.

Konfliktgruppen: **G-S1** (`session.py`), **G-A** (`session_abgleich.py`), **G-HOOK** (`git-hooks/pre-commit`, `pruefe_sperren.py`). Die Konfliktmatrix führt A51-P1…P4 zusätzlich unter G-C – das stammt aus der ursprünglich geplanten Modulaufteilung (`session_sperren.py`) und ist mit dem obigen Stand zu lesen.

#### A51-P1: Datei-Claim

- **Priorität:** niedrig · **Abhängigkeiten:** A47-P5 (abgeschlossen) · **Dateien:** `definitions/tools/session.py` (erweitern), `definitions/tools/tests/test_datei_locks.py` (neu)
- **AK-Bezug:** AK-1

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | erster Datei-Claim | `datei claim <pfad>` | Exit 0, Datei `wissen/aufgaben/.sperren/dateien/<sha256(normalisiert)>.json` mit Halter, Aufgabe, Lease |
| 2 | zweiter durch andere Session | | Exit 4, Meldung mit Halter und Aufgabe |
| 3 | Normalisierung | `./x` vs. `x` | dieselbe Sperre |

#### A51-P2: Kopplung Aufgabe → Dateien (atomar) und Release

- **Priorität:** niedrig · **Abhängigkeiten:** A51-P1 · **Dateien:** `definitions/tools/session.py` (erweitern), `test_datei_locks.py`
- **AK-Bezug:** AK-2

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Kopplung | Aufgabe mit drei Dateien | alle drei gesperrt |
| 2 | Teilkonflikt | eine Datei fremd gesperrt | Exit 4, **keine** der drei gesperrt (Rollback) |
| 3 | Release | Aufgabe freigeben | alle drei Datei-Sperren frei |

#### A51-P3: Reaper für tote Datei-Sperren

- **Priorität:** niedrig · **Abhängigkeiten:** A46-P2 (abgeschlossen), A51-P1 · **Dateien:** `definitions/tools/session_abgleich.py`, `test_datei_locks.py`
- **AK-Bezug:** AK-4
- **Hinweis:** A50-F7 ändert `session_abgleich.py` im laufenden A50 – daher ebenfalls erst nach dem A50-Merge.

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | tote Halterin | Abgleich | Datei-Sperren frei, Log-Zeile |
| 2 | lebende Halterin | | Sperre bleibt |

#### A51-P4: Commit-Barriere

- **Priorität:** niedrig · **Abhängigkeiten:** A51-P2, A50-P1 – **Umsetzung erst nach dem A50-Merge** (A50-P1 ist noch nicht umgesetzt; Anordnung der Projektleitung) · **Dateien:** `definitions/tools/pruefe_sperren.py` (neu), `definitions/git-hooks/pre-commit` (neu), `test_datei_locks.py`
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

# Feinplanung A50: Sperr-Durchsetzung und Session-Regeln

> Feinplanung des `planner` (2026-12-13) zu [A50](/aufgaben/a50-sperr-durchsetzung.md), aufbauend auf der Welle-3-Planung oben (A50-P1…P3) und dem Folgeauftrag aus dem A47-Review (W2/H10). Ändert **keine** Aufgaben-Metadaten (`task_status`, `phase`, `freigabe`, `owner`) und keine Wellen-Freigabe.

## Ausgangslage & Festlegungen

- **Freigabe geprüft:** A50 trägt `freigabe: true`; Welle W3 ([wellen/w3.md](/wellen/w3.md)) trägt `freigabe: true` — beide Gates sind offen.
- **Abhängigkeiten umgesetzt:** A45–A49, A46-W und A52 sind abgeschlossen. Der Claim liegt in `definitions/tools/session.py` (`belege_aufgabe`, `gib_aufgabe_frei`, `sperr_pfad` → `wissen/aufgaben/.sperren/<aufgabe>.lock`); `sessions_api.py` liest die Registry bereits tolerant.
- **AK-6 (Abschluss):** kein eigenes Paket — nach F1–F8 ist die Root-Suite grün (`python3 -m pytest definitions/tools/tests definitions/app/tests -q`), der Spiegel `tools/` bzw. `app/` erzeugt und der Stand durch den Projektmanager committed und gepusht.
- **Testregeln:** Es gelten die „Verbindlichen Testregeln für alle W3-Pakete" oben (nur `tmp_path`-Bundles, injizierte Zeit/PID/Probe, keine echten Prozesse, danach Spiegel erzeugen und Suite laufen lassen).
- **Paket-Namen:** `A50-F1…F8` sind die feingranulare Zerlegung; F1–F3 verfeinern das Grobpaket A50-P1, F4 verfeinert A50-P2, F5/F6 verfeinern A50-P3, F7/F8 sind Ergänzungen aus dem A47-Review bzw. der A52-Lücke.

| Feinpaket | verfeinert | Inhalt |
|---|---|---|
| A50-F1 | A50-P1 | Sperr-Lese-/Prüf-Helfer in `sessions_api` |
| A50-F2 | A50-P1 | Durchsetzung in den vier Schreib-Endpunkten + 409 + `sperre` in `/api/file` |
| A50-F3 | A50-P1 | UI-Warnung in `detail.js` |
| A50-F4 | A50-P2 | verbindliche Regeln in beiden `AGENTS.md` |
| A50-F5 | A50-P3 | Start-Abgleich in `start.sh` |
| A50-F6 | A50-P3 | README-Doku zu Sperr-Semantik, Lease, Menschen-Kanal, Postfach |
| A50-F7 | neu (A47-Review W2/H10) | Abgleich sammelt A47-Sperren (`wissen/aufgaben/.sperren/`) ein |
| A50-F8 | neu (A52-Lücke) | `setup.sh` verteilt `wissen/aufgaben/.sperren/` in Zielprojekte |

**Festlegungen (Standardentscheidungen, in „Offene Punkte" bestätigbar):**

1. **Helfer-Ort:** Die Sperrprüfung wohnt in `definitions/app/sessions_api.py` (dort liegen bereits `session`-Import, Bundle-Wurzel und das A47-Sperrverzeichnis). `server.py` bleibt reine Verdrahtung; keine zweite Kopie der Pfadlogik.
2. **Datentransport zur UI:** `GET /api/file` liefert top-level ein neues Feld `sperre` (`{aufgabe, halter, rolle, unter_agenten, dateien, seit, erneuert}` oder `null`). Das ist die einzige Datenquelle der Warnung — kein neuer Endpunkt, kein Polling.
3. **AK-1 für Anlege-Endpunkte:** Der Guard wird in allen vier Endpunkten aufgerufen, kann aber nur bestehende Ziele sperren. `/api/task` prüft die `parent`-Aufgabe (falls angegeben), `/api/welle` den ersten Kandidatenpfad `wellen/<kuerzel>.md`. Das Anlegen einer wirklich neuen Datei wird nie blockiert.
4. **Menschen-Kanäle bleiben ausgenommen:** `/api/freigabe` und `/api/session/loeschen-markieren` sind nicht Teil der vier Endpunkte aus AK-1. Ein `X-Session-Id`-Kopf ändert daran nichts; sie bleiben erlaubt.
5. **Legacy-Sperren:** F7 sammelt A47-Sperren ein und liest das alte Verzeichnis `wissen/sessions/sperren/` weiter, damit beim Upgrade keine vorhandene Sperre stehen bleibt.
6. **`setup.sh`-Muster:** `wissen/aufgaben/.sperren/` kommt in den bestehenden A52-Block (F8). A52 ist abgeschlossen, verteilt aber nur die drei Session-Muster.

## Aufgabenliste (TDD-Pakete)

### A50-F1: Sperr-Lese-/Prüf-Helfer in `sessions_api`

- **Priorität:** hoch · **Abhängigkeiten:** keine (A47 abgeschlossen) · **Konfliktgruppen:** G-SESSAPI, G-T50
- **Dateien:** `definitions/app/sessions_api.py`, `definitions/app/tests/test_sperr_durchsetzung.py` (neu)
- **Ziel:** `sperre_fuer_pfad(pfad) -> dict | None` liest die A47-Sperre tolerant und liefert die UI-/Meldungsfelder. `pruefe_schreibsperre(pfad, session_id)` wirft `SperreFehler` (neue Domänen-Exception) nur bei fremdem Halter und vorhandener Session-ID. Pfade werden über `okf_bundle.resolve_path` normalisiert; Aufgabenschlüssel ist der Dateistamm.
- **AK-Bezug:** AK-1 (Grundlage), AK-5

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Sperre vorhanden | Lock `aufgaben/.sperren/a1.lock` mit `halter: "s1"`, `dateien: ["definitions/app/server.py"]`; `sperre_fuer_pfad("aufgaben/a1.md")` | Dict mit `halter == "s1"` und der Datei; keine Ausnahme |
| 2 | Keine Sperre | keine Lock-Datei | `None` |
| 3 | Kaputte Sperrdatei | ungültiges JSON in `a1.lock` | `None`, keine Ausnahme (kein 500er) |
| 4 | Pfad-Varianten | `aufgaben/a1.md`, `./aufgaben/a1.md`, absoluter Pfad unter Bundle-Root | identische Sperre (Normalisierung) |
| 5 | Fremder Halter | `pruefe_schreibsperre("aufgaben/a1.md", "s2")` | `SperreFehler`; Meldung enthält `s1` **und** die gehaltene Datei |
| 6 | Eigener Halter | gleiche Sperre, `session_id="s1"` | keine Ausnahme |
| 7 | Ohne Session-ID (Mensch) | gleiche Sperre, `session_id=None` | keine Ausnahme |
| 8 | Pfad-Ausbruch | `"../fremd.md"` | `okf_bundle.BundlePfadFehler`; keine Sperrdatei wird gelesen |
| 9 | Wellen-Pfad | `aufgaben/.sperren/w3.lock`, dann `sperre_fuer_pfad("wellen/w3.md")` | erkennt den Stamm `w3` (gleiche Funktion für Wellen-Dateien) |

### A50-F2: API-Durchsetzung, 409-Mapping und `sperre` in `/api/file`

- **Priorität:** hoch · **Abhängigkeiten:** A50-F1 · **Konfliktgruppen:** G-SRV, G-T50 (seriell nach F1, gleiche Testdatei)
- **Dateien:** `definitions/app/server.py`, `definitions/app/tests/test_sperr_durchsetzung.py`
- **Ziel:** `SperreFehler` → HTTP 409 in `_domaenen_fehler`; `X-Session-Id` (getrimmt, leer = Mensch) auslesen; Guard in `/api/nachtrag`, `/api/task` (parent), `/api/welle` (Kandidat) und `/api/meta`; `/api/file` ergänzt `sperre`. In `/api/meta` bleibt der 403 für `freigabe` vorrangig.
- **AK-Bezug:** AK-1, AK-5
- **Nachtrag 2026-12-14 (Umsetzung):** `/api/welle` kann konstruktionsbedingt **kein** 409 liefern — eine neue Welle existiert nie als gesperrte Datei, und `_freier_pfad` verhindert Überschreiben. Der Endpunkt bleibt mit `X-Session-Id`-Guard abgesichert (Defense-in-Depth), Testfall 5 deckt daher die drei blockierbaren Endpunkte ab.

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | T1 fremde Halterin | POST `/api/meta` mit `X-Session-Id: s2` auf von `s1` gesperrte Aufgabe | 409; JSON-`error` nennt `s1` und die Dateien; Datei-Hash unverändert |
| 2 | T2 Halterin selbst | gleiche Anfrage mit `X-Session-Id: s1` | 200; Änderung geschrieben |
| 3 | T3 ohne Kopf (Mensch) | gleiche Anfrage ohne Kopf | 200; kein 409 |
| 4 | T4 Aufgabe ohne Sperre | Kopf `s2`, keine Lock-Datei | 200 |
| 5 | Leerer Kopf | `X-Session-Id: "   "` | wie Mensch (200) |
| 6 | `/api/nachtrag` fremd | gesperrte Aufgabe, fremder Kopf | 409; Body-Hash unverändert |
| 7 | `/api/task` mit gesperrtem parent | `parent` zeigt auf fremd gesperrte Aufgabe | 409; keine neue Aufgaben-Datei |
| 8 | `/api/task` ohne parent | fremder Kopf | 200; Datei entsteht |
| 9 | `/api/welle` Kandidat gesperrt | Lock `aufgaben/.sperren/<kuerzel>.lock`, fremder Kopf | 409; keine Welle |
| 10 | `/api/welle` frei | fremder Kopf, kein Lock | 200; Welle entsteht |
| 11 | `/api/file` gesperrt | GET auf gesperrte Aufgabe | 200; top-level `sperre` mit Halter/Dateien |
| 12 | `/api/file` ungesperrt | GET | 200; `sperre is null` |
| 13 | 403 vor 409 | gesperrte Aufgabe, `freigabe` im Meta-Body, fremder Kopf | 403 (Menschen-Recht), Datei unverändert |
| 14 | Fehlerformat | 409-Antwort | JSON `{error: …}`, kein Traceback, deutsch |
| 15 | Nur Lesen | GET `/api/file` zweimal | Sperrdatei-Hash/mtime unverändert |

### A50-F3: UI-Warnung bei gesperrter Aufgabe (`detail.js`)

- **Priorität:** hoch · **Abhängigkeiten:** A50-F2 (Feld `sperre`) · **Konfliktgruppen:** G-UI3, G-TUI50
- **Dateien:** `definitions/app/static/js/detail.js`, `definitions/app/tests/test_sperr_ui.py` (neu)
- **Ziel:** `erstelleSessionSperrHinweis(daten)` wird in `erstelleKopf` eingehängt, wenn `daten.sperre` gesetzt ist. Element-ID `detail-session-sperre-hinweis`, `role="status"`, Text über `textContent` (XSS-sicher): Halter, ggf. Dateien. Schreibaktionen werden nicht verändert (die Warnung informiert nur; der Server bleibt die Barriere).
- **AK-Bezug:** AK-1 (UI-Teil), AK-5; Testfall T7

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Warnung sichtbar | DOM-Harness, `/api/file`-Daten mit `sperre: {halter: "s123", dateien: ["a.md"]}` | `#detail-session-sperre-hinweis` vorhanden; Text enthält `s123` und `a.md` |
| 2 | Keine Warnung ohne Sperre | `sperre: null` bzw. Feld fehlt | kein Element mit dieser ID |
| 3 | XSS-sicher | `halter: "<script>alert(1)</script>"` | als Text sichtbar, kein `script`-Element, keine Ausführung |
| 4 | Keine Aktionsänderung | gesperrt vs. ungesperrt | gleiche Status-/Owner-/Nachtrag-Aktionen wie vorher |
| 5 | Eindeutig | wiederholtes Rendern | genau ein Hinweis-Element |

**Moli-Szenarien (tester):** S1 Aufgabe mit fremder Sperre öffnen → Warnung mit Halter, keine JS-Konsole-Fehler · S2 Aufgabe ohne Sperre → keine Warnung · S3 Sperre mit Sonderzeichen im Halter → Anzeige als Text, keine Ausführung. Test-Bundle `/tmp/opencode/moli-bundle`, nie `/content/pmTool/wissen`.

### A50-F4: Verbindliche Regeln in beiden `AGENTS.md`

- **Priorität:** hoch · **Abhängigkeiten:** keine (Semantik aus A47/A48/A49 liegt vor) · **Konfliktgruppen:** G-RULE, G-TRULE
- **Dateien:** `AGENTS.md`, `definitions/AGENTS.md`, `definitions/app/tests/test_agents_regel_session.py` (neu)
- **Ziel:** Beide Dateien enthalten byte-identisch den Abschnitt „Session-Koordination": Start-Abgleich, Claim vor jeder Beauftragung, Halter = Arbeitssession (Unter-Agenten verliehen), Postfach bei jedem Rundenwechsel, Release nach Abschluss, fremde Sperren nie brechen (nur Abgleich/Menschen-Kanal), Reiter „Sessions". Der Test überspringt sich in verteilten Zielprojekten, wenn `definitions/AGENTS.md` fehlt.
- **AK-Bezug:** AK-2, AK-5; Testfall T5

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Abschnitt vorhanden | beide Dateien lesen | Überschrift „Session-Koordination" in beiden |
| 2 | Byte-identisch | `sha256` beider Dateien | gleich |
| 3 | Inhalt vollständig | Regex-Checkliste über den Abschnitt | Claim, Postfach, Release, „nie brechen", „Sessions" treffen zu |
| 4 | Bestand erhalten | bekannte Überschriften (z. B. „Code-Stil & Technik") | weiterhin vorhanden; Abschnitt ist der letzte |
| 5 | Keine Duplikate | zweiter Lauf/Textprüfung | genau ein Abschnitt je Datei |

### A50-F5: Start-Abgleich in `start.sh`

- **Priorität:** mittel · **Abhängigkeiten:** A46 (`aufraeumen` vorhanden) · **Konfliktgruppen:** G-START, G-TSTART
- **Dateien:** `start.sh`, `definitions/app/tests/test_start_skript.py`
- **Ziel:** Neue Funktion `session_abgleich_start` als Schritt „6c" nach dem Code-Graph (6b) und vor „7) App starten": ruft `BUNDLE_ROOT="$BUNDLE_ROOT" python3 "$PROJEKT/tools/session.py" aufraeumen`. Schutz bei `--dry-run` und gesetztem `PYTEST_CURRENT_TEST`; best effort (Exit ignoriert, Warnung); fehlendes Werkzeug ist eine Warnung, kein Abbruch.
- **AK-Bezug:** AK-3, AK-5; Testfall T6

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Wird aufgerufen | Mini-Projekt mit Stub `tools/session.py`, der `$*` protokolliert; `PYTEST_CURRENT_TEST` entfernt | Protokoll enthält `aufraeumen`; Ausgabe „Session-Abgleich"; Reihenfolge nach „Code-Graph" und vor „App starten" |
| 2 | `--dry-run` | Start mit `--dry-run` | Stub nicht aufgerufen |
| 3 | Testschutz | `PYTEST_CURRENT_TEST` gesetzt | Stub nicht aufgerufen |
| 4 | Best effort | Stub endet mit Exit 1 | `start.sh` endet 0; Warnung; Serverstart läuft |
| 5 | Werkzeug fehlt | kein `tools/session.py` | Warnung; Start läuft weiter |
| 6 | Bundle-Wurzel durchgereicht | Stub protokolliert `BUNDLE_ROOT` | entspricht dem Start-Wert |
| 7 | Erfolg ohne Warnung | Stub Exit 0 | keine Fehlerwarnung in der Ausgabe |

### A50-F6: Doku zu Sperr-Semantik, Lease, Menschen-Kanal und Postfach

- **Priorität:** mittel · **Abhängigkeiten:** A50-F1…F5, F7 (Semantik steht) · **Konfliktgruppen:** G-DOC, G-TDOKU
- **Dateien:** `README.md`, `definitions/README.md`, `definitions/app/tests/test_session_doku.py` (neu)
- **Ziel:** Ein Abschnitt „Session-Koordination" in `README.md` (und ein Kurzverweis mit denselben Stichworten in `definitions/README.md`) beschreibt: Aufgabe claimen → arbeiten → freigeben, `X-Session-Id` und 409, Lease/TTL nur weich (Lebendigkeit entscheidet), Menschen-Kanal (App ohne Kopf; Freigabe/Lösch-Markierung nur Projektleitung), Postfach bei Rundenwechsel, Start-Abgleich, Reiter „Sessions". Keine Secrets, keine absoluten Pfade.
- **AK-Bezug:** AK-4, AK-5

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | README-Inhalt | Textprüfung | Abschnitt mit `Sperre`, `Lease`, `X-Session-Id`, `Postfach`, `Menschen-Kanal` |
| 2 | Definitions-README | Textprüfung | Kurzabschnitt/Verweis mit denselben Stichworten |
| 3 | Keine sensiblen Daten | Regex auf Tokens/Passwörter/absolute Pfade | keine Treffer |
| 4 | Bestand erhalten | bekannte README-Überschriften | weiterhin vorhanden |

### A50-F7: Abgleich sammelt A47-Sperren ein (A47-Review W2/H10)

- **Priorität:** hoch · **Abhängigkeiten:** A46-P2, A47 (abgeschlossen) · **Konfliktgruppe:** G-A
- **Dateien:** `definitions/tools/session_abgleich.py`, `definitions/tools/tests/test_session_abgleich.py`, Spiegel `tools/session_abgleich.py` + `tools/tests/test_session_abgleich.py`
- **Ziel:** `_sperrdateien_der_session` liest primär `session.aufgaben_sperren_verzeichnis()` (`*.lock`, JSON mit `halter`/`aufgabe`): Treffer über `halter` oder Registry-Name `aufgabe:<stamm>`. Das Legacy-Verzeichnis `session.sperren_verzeichnis()` (`wissen/sessions/sperren/`) bleibt zweite Quelle für Alt-Sperren/Datei-Sperren. Dedupe nach Pfad, damit nie doppelt gelöscht/geloggt wird.
- **AK-Bezug:** AK-3 (Feature-Regel „keine stehenbleibende Sperre"), AK-5; Folgeauftrag aus A47-Review

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | A47-Sperre über Halter | Registry `s1` tot, `wissen/aufgaben/.sperren/a45.lock` mit `halter: s1` | Sperre weg, Registry weg, eine Log-Zeile |
| 2 | A47-Sperre über Registry-Namen | Registry-Liste `aufgabe:a45`, Lock-Halter abweichend/unlesbar | Sperre wird über den Stamm `a45` gefunden und freigegeben |
| 3 | Lebende Halterin | Probe lebendig | Lock und Registry bleiben; keine Log-Zeile |
| 4 | Legacy bleibt | Lock unter `wissen/sessions/sperren/alt.lock`, Halter `s1` | weiterhin freigegeben |
| 5 | Dedupe | gleiche Aufgabe als Registry-Name **und** A47-Lock **und** Legacy-Lock | genau eine Log-Zeile, kein doppeltes `unlink` |
| 6 | Kaputtes A47-Lock | ungültiges JSON, Halter unlesbar, nicht registriert | kein Absturz, keine Freigabe |
| 7 | Idempotenz | zweiter Abgleich | keine Änderung, keine doppelten Log-Zeilen (bestehende Tests bleiben grün) |

### A50-F8: `setup.sh` verteilt `wissen/aufgaben/.sperren/`

- **Priorität:** mittel · **Abhängigkeiten:** A52 (abgeschlossen) · **Konfliktgruppen:** G-SETUP, G-TSETUP
- **Dateien:** `definitions/setup.sh`, `definitions/tools/tests/test_verteilung.py`
- **Ziel:** `GITIGNORE_SESSION_MUSTER` um `wissen/aufgaben/.sperren/` erweitern (gleicher Blockmarker, idempotent, `--force` schreibt nur den Block). Aufgaben-`.md` bleibt nicht ignoriert.
- **AK-Bezug:** A50-Kontext (A52-Lücke), AK-5

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Erstinstallation | `setup.sh` in leeres Ziel | `.gitignore` enthält das vierte Muster im Block |
| 2 | Idempotenz | zweiter Lauf | Datei byte-identisch (bestehende A52-Tests greifen automatisch) |
| 3 | `git check-ignore` | Zielprojekt | `wissen/aufgaben/.sperren/a50.lock` Exit 0 (ignoriert); `wissen/aufgaben/a50.md` Exit 1 |
| 4 | `--force` | vorhandener Block | nur der Block wird neu geschrieben; Fremdinhalt bleibt (bestehender H6-Test) |
| 5 | Fremdinhalt | `.gitignore` mit eigenen Zeilen | eigene Zeilen unverändert |

## Reihenfolge & Abhängigkeiten (A50)

```
A50-F1 ─► A50-F2 ─► A50-F3 ─┐
A50-F4 ─────────────────────┤
A50-F5 ─────────────────────┤
A50-F7 ─────────────────────┼─► A50-F6 (Doku zuletzt)
A50-F8 ─────────────────────┘
```

**Empfohlene Bearbeitungsreihenfolge (Priorität + Abhängigkeit):**

1. **A50-F4** (Regeln, sofort; eigene Dateigruppe)
2. **A50-F1** → 3. **A50-F2** → 4. **A50-F3** (Server-Kette, gleiche Testdatei F1/F2)
5. **A50-F7** (Abgleich-Format, parallel zu 1–4 möglich)
6. **A50-F5** (Start, parallel zu 1–4 möglich)
7. **A50-F8** (Setup-Muster, parallel zu 1–4 möglich)
8. **A50-F6** (Doku, zuletzt)

**Parallelisierbar:** F4 ‖ F7 ‖ F5 ‖ F8 gleichzeitig; die Kette F1 → F2 → F3 läuft parallel dazu. F6 erst, wenn die Semantik aus F1–F5/F7 feststeht.

## Konfliktmatrix (A50)

| Gruppe | Dateien | Pakete (strikt nacheinander) |
|---|---|---|
| G-SESSAPI | `definitions/app/sessions_api.py` | A50-F1 |
| G-T50 | `definitions/app/tests/test_sperr_durchsetzung.py` | A50-F1 → A50-F2 |
| G-SRV | `definitions/app/server.py` | A50-F2 |
| G-UI3 | `definitions/app/static/js/detail.js` | A50-F3 |
| G-TUI50 | `definitions/app/tests/test_sperr_ui.py` | A50-F3 |
| G-RULE | `AGENTS.md`, `definitions/AGENTS.md` | A50-F4 (byte-identisch in einem Schritt) |
| G-TRULE | `definitions/app/tests/test_agents_regel_session.py` | A50-F4 |
| G-START | `start.sh` | A50-F5 |
| G-TSTART | `definitions/app/tests/test_start_skript.py` | A50-F5 |
| G-DOC | `README.md`, `definitions/README.md` | A50-F6 |
| G-TDOKU | `definitions/app/tests/test_session_doku.py` | A50-F6 |
| G-A | `definitions/tools/session_abgleich.py`, `definitions/tools/tests/test_session_abgleich.py` | A50-F7 |
| G-SETUP | `definitions/setup.sh` | A50-F8 |
| G-TSETUP | `definitions/tools/tests/test_verteilung.py` | A50-F8 |

Außer G-T50 (F1/F2) hat jedes Paket eine eigene Dateigruppe; alle anderen Pakete sind dateidisjunkt.

## Offene Punkte / Fragen an die Projektleitung

1. **AK-1 bei Anlege-Endpunkten:** Soll `/api/task` nur `parent` und `/api/welle` den ersten Kandidatenpfad prüfen (Default), oder gilt die Sperrprüfung ausdrücklich nur für die pfadbasierten Endpunkte `/api/nachtrag` und `/api/meta`?
2. **Neues Feld `sperre` in `/api/file`:** Es ist nicht in `wissen/projekt/technische-spec.md` (A50s betroffene Dateien nennen sie nicht). Nachziehen in F6 oder als Folgeaufgabe?
3. **Legacy-Verzeichnis:** Soll F7 `wissen/sessions/sperren/` weiter einsammeln (Default: ja, keine stehenbleibende Sperre) oder nach dem A47-Umstieg endgültig aufgeben?
4. **A52-Lücke:** F8 unter A50 führen (Default) oder als neue Aufgabe im Wellen-3-Kontext anlegen?
5. **UI-Reichweite:** Die Warnung erscheint nur im Detail (AK-1/T7). Auch in der Liste/Übersicht anzeigen (Default: nein, kein neuer Scope)?

## A53: Status-Rücksetzung auf Offen (Priorität hoch)

Konfliktgruppen: **G-META** (`meta.py` + `test_meta.py`), **G-APIW** (`test_api_schreiben.py`), **G-UI3** (`detail.js`, geteilt mit A50-P1/A50-F3) + **G-DT** (`test_detail.py`), **G-UIN** (`test_unteraufgabe_ui.py`, `test_schreibschuetzt_ui.py`).

**Grundlagen (Fundstellen, 2026-12-13 geprüft)**

- `definitions/app/meta.py`: `STATUS_WERTE = ("Klarung", "Geschlossen")`, `TASK_STATUS_ZIELE = {"Klarung": "in Klärung", "Geschlossen": "abgeschlossen"}`, `_pruefe_status` mit R1-Fehlermeldung; `setzen` schreibt `task_status` nur bei vorhandenem `task_status` (sonst `status`), `owner` nur bei Übergabe, `freigabe` immer als `RechteFehler`.
- `definitions/app/server.py` (`/api/meta`, Z. 152–170): reicht `owner`/`status`/`welle` bereits durch, enthält keine eigene Status-Whitelist → **voraussichtlich keine Änderung**.
- `definitions/app/static/js/detail.js`: `STATUS_KNOEPFE` (Z. 81) steuert Rendering und die gemeinsame Sperrlogik in `erstelleAktionen`; `speichereMeta` ist generisch → ein zusätzlicher Eintrag genügt, keine Verzweigung nötig. `style.css` unverändert (wiederverwendete `.knopf`-Klassen).
- Kein `app/`-Spiegel im Projektroot (nur `tools/`): maßgeblich ist ausschließlich `definitions/app/`.
- Bestehende R1-Tests, die **bewusst** angepasst werden: `test_meta.py::test_t7_pipeline_status_verboten` (enthält `Offen`), `test_api_schreiben.py::test_t8_meta_pipeline_status_ist_403` (parametrisiert mit `Offen`), `test_detail.py::test_status_knoepfe_sind_genau_klarung_und_geschlossen` + `test_status_knoepfe_ohne_pipeline_status` + `test_a12_2_doppelklick_status_schreibt_nur_einmal` (Sperrliste), `test_unteraufgabe_ui.py::test_t32_knopf_sichtbarkeit`, `test_schreibschuetzt_ui.py::test_t4_ohne_exaktes_signal_bleibt_die_ui_bedienbar` (`statusKnoepfe == 2`).
- Baseline vor A53: relevante Teilmenge (`test_meta`, `test_api_schreiben`, `test_detail`, `test_unteraufgabe_ui`, `test_schreibschuetzt_ui`, `test_status`) 341 Tests grün. Testbefehl: `python3 -m pytest definitions/app/tests -q`.
- Der R1-Entscheid ist bereits im Entscheidungslog (2026-12-13, „App darf Status ‚Offen' setzen") festgehalten; `wissen/features.md`/Feature-Datei pflegt nach der Umsetzung PM/documenter.

**Entscheidungen (revisierbar)**

- **E1:** Der Knopf `Offen` wird wie die beiden bestehenden immer gerendert (Reihenfolge `Klarung, Geschlossen, Offen`). AK-5 verlangt Bedienbarkeit bei `Klarung`/`Geschlossen`, schließt andere Zustände nicht aus; eine Sichtbarkeits-Sonderregel wäre Zusatzlogik. Alternative (nur bei `Klarung`/`Geschlossen` anzeigen) wäre ein eigener Testfall.
- **E2:** `phase: 2 Planung` wird nur geschrieben, wenn der `phase`-Schlüssel vorhanden ist (wortgetreu AK-2). Wellen haben kein `phase` und bekommen keins.
- **E3:** `owner` bleibt unverändert, weil die Rücksetzung ihn nie an `meta.setzen` übergibt.
- **E4:** Bei Dateien mit `task_status` führt dieser (bestehende `_hat_task_status`-Regel); ein daneben vorhandenes `status`-Feld bleibt unberührt.
- **E5:** `freigabe` bleibt fail-closed 403 (auch bei `false`), geprüft vor allen anderen Schritten.

### A53-P1: `meta.setzen` um Zielstatus `Offen` erweitern

- **Priorität:** hoch · **Abhängigkeiten:** keine · **Dateien:** `definitions/app/meta.py`, `definitions/app/tests/test_meta.py`
- **Ziel:** `STATUS_WERTE = ("Klarung", "Geschlossen", "Offen")`; `TASK_STATUS_ZIELE["Offen"] = "offen"`; bei Zielstatus `Offen` zusätzlich `phase: 2 Planung`, wenn `phase` vorhanden; `_pruefe_status`-Meldung und Modul-Docstring nennen alle drei erlaubten Werte (R1 erweitert).
- **AK-Bezug:** AK-1, AK-2, AK-3, AK-4

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Offen auf Aufgabe aus Klärung | Datei `task_status: zur Abnahme`, `phase: 5 Abnahme`, `owner: mensch`, `freigabe: true`; `meta.setzen(AUFGABE, status="Offen")` | `task_status: offen`, `phase: 2 Planung`, `owner: mensch`, `freigabe: true`, kein `status`-Feld, Body-Hash identisch |
| 2 | Offen auf Welle ohne task_status | `WELLE` mit `status: Geschlossen`, kein `phase`; `meta.setzen(WELLE, status="Offen")` | `status: Offen`, kein `task_status`, kein `phase`, Body-Hash identisch |
| 3 | Fehlendes phase-Feld | Aufgabe `task_status: abgeschlossen` ohne `phase`; `status="Offen"` | `task_status: offen`, `phase` wird **nicht** angelegt |
| 4 | owner bleibt unverändert | Aufgabe `owner: mensch`; nur `status="Offen"` | `owner: mensch` (weder geändert noch entfernt) |
| 5 | freigabe kombiniert | `meta.setzen(AUFGABE, status="Offen", freigabe=True)` bzw. `False` | `RechteFehler`, `okf_bundle.set_meta` nicht aufgerufen, Datei-Hash unverändert |
| 6 | task_status führt | Datei mit `task_status: abgeschlossen` **und** `status: Geschlossen` | nur `task_status: offen` geschrieben, `status: Geschlossen` bleibt |
| 7 | R1-Test angepasst (bewusst) | `test_t7_pipeline_status_verboten` | `Offen` aus der Verbotsliste entfernt; `In Arbeit`, `Testing`, `Dokumentation` weiterhin `RechteFehler` |
| 8 | Rohe task_status-Werte bleiben verboten | `status` = `in Klärung`, `zur Abnahme`, `abgeschlossen`, `pausiert` | `RechteFehler`, Datei unverändert |
| 9 | Regression Mapping-Konsistenz | `test_task_status_ziele_passen_zum_status_mapping` (unverändert) | grün: `Offen → offen`, `status.TASK_STATUS_MAPPING["offen"][0] == "Offen"` |

Regressionen: `test_t4`/`test_t5`/`test_t6` (Klarung/Geschlossen), `test_t10_kombiniert_ein_schreibvorgang`, Reserviert-/Pfadschutz-Tests bleiben unverändert grün.

### A53-P2: API-Pfad `POST /api/meta` absichern

- **Priorität:** hoch · **Abhängigkeiten:** A53-P1 · **Dateien:** `definitions/app/tests/test_api_schreiben.py`, `definitions/app/server.py` (nur Prüfung, voraussichtlich unverändert)
- **Ziel:** `POST /api/meta` mit `status: "Offen"` liefert 200 und das neue Frontmatter; der bestehende 403-Pfad für `freigabe` und unbekannte Statuswerte bleibt.
- **AK-Bezug:** AK-1, AK-3, AK-4, AK-6

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Offen auf Aufgabe | Datei `zur Abnahme`/`phase: 5 Abnahme`; POST `{path, status: "Offen"}` | 200, `frontmatter.task_status == "offen"`, `frontmatter.phase == "2 Planung"`, Datei enthält beide Zeilen |
| 2 | Offen auf Welle | POST `{path: WELLE, status: "Offen"}` | 200, `status: Offen`, kein `phase`/`task_status` in der Datei |
| 3 | owner unverändert | Datei `owner: mensch`; POST nur `status: "Offen"` | 200, `owner: mensch` |
| 4 | freigabe weiter 403 | `{status: "Offen", freigabe: true}` und `freigabe: false` | 403, Datei-Hash unverändert |
| 5 | R1-Test angepasst (bewusst) | `test_t8_meta_pipeline_status_ist_403` | `Offen` aus der Parametrisierung entfernt (`Testing`, `In Arbeit`, `Dokumentation` bleiben 403) |
| 6 | Unbekannte Zielwerte | POST `status` = `in Klärung`, `zur Abnahme`, `abgeschlossen`, `pausiert` | 403, Datei unverändert |
| 7 | Reserviertes Ziel | POST `{path: "index.md", status: "Offen"}` | 400/403, Datei unverändert |

Regressionen: `test_n2_verbotener_status_vor_fehlender_datei_ist_403`, `test_k2_meta_*`, `test_a28_*` bleiben unverändert grün; `test_t12_kein_teilzustand` deckt die Kombinationsfälle weiter ab.

### A53-P3: Detailansicht – dritter Status-Knopf `Offen`

- **Priorität:** hoch · **Abhängigkeiten:** A53-P1 · **Dateien:** `definitions/app/static/js/detail.js`, `definitions/app/tests/test_detail.py`
- **Ziel:** `STATUS_KNOEPFE = ["Klarung", "Geschlossen", "Offen"]`; der gemeinsame Klick-Handler schreibt `{path, status: "Offen"}` über `/api/meta`, sperrt währenddessen **alle** Status-Knöpfe und lädt nach Erfolg die Detailansicht neu; Fehlerpfad unverändert (kein Zustandswechsel).
- **AK-Bezug:** AK-5, AK-6

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Konstante angepasst (bewusst) | `detail.STATUS_KNOEPFE` | `["Klarung", "Geschlossen", "Offen"]` |
| 2 | Kein Pipeline-Status (bewusst angepasst) | Parametrisierung `In Arbeit`, `Testing`, `Dokumentation` | weiterhin nicht enthalten; `Offen` aus der Liste gestrichen |
| 3 | Klick aus Klärung | Datei `task_status: in Klärung`; Offen-Knopf klicken (Node-DOM-Lauf gegen echten Server) | genau ein POST `/api/meta` mit `{path, status: "Offen"}`; Erfolgsmeldung „Status gespeichert."; danach Statusmarke `Offen`, aktiver Knopf nur `Offen` |
| 4 | Klick aus Geschlossen | Datei `task_status: abgeschlossen` | gleiches Ergebnis |
| 5 | Doppelklick auf Offen | zwei überlappende Klicks ohne Browser-Deduplizierung | genau ein POST; währenddessen `gesperrt.status == [true, true, true]`, danach `[false, false, false]` |
| 6 | 403-Fehlerpfad für Offen | Fetch-Proxy ersetzt den gesendeten Status durch `In Arbeit`; Proxy zeichnet zusätzlich `urspruenglicherStatus` (`Offen`) auf | POST-Status 403; Fehler sichtbar, keine Erfolgsmeldung; Statusmarke bleibt `Klarung`; Datei unverändert; genau eine Dateiladung |
| 7 | Bestehenden Doppelklick-Test anpassen (bewusst) | `test_a12_2_doppelklick_status_schreibt_nur_einmal` | Sperrlisten jetzt dreibuchtig `[True, True, True]` / `[False, False, False]` |

Regression: `test_t10_verbotener_status_403_...` (Klarung-Knopf, `In Arbeit`) bleibt grün. **Achtung:** `detail.js` ist G-UI3 und wird auch von A50-P1/A50-F3 berührt → A53-P3 erst danach auf `detail.js` vergeben.

### A53-P4: Nachbar-UI-Tests nachziehen (Test-only)

- **Priorität:** mittel · **Abhängigkeiten:** A53-P3 · **Dateien:** `definitions/app/tests/test_unteraufgabe_ui.py`, `definitions/app/tests/test_schreibschuetzt_ui.py`
- **Ziel:** Die durch P3 rot gewordenen Zähl-/Listen-Annahmen bewusst aufziehen; keine Produktivdateien. Danach ist die gesamte Suite grün.
- **AK-Bezug:** AK-5, AK-6

| # | Testfall | Ausführung | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Unteraufgaben-Sicht | `test_t32_knopf_sichtbarkeit` | erwartete Status-Knöpfe `["Klarung", "Geschlossen", "Offen"]` |
| 2 | Schreibschutz los | `test_t4_ohne_exaktes_signal_bleibt_die_ui_bedienbar` | `statusKnoepfe == 3` |
| 3 | Schreibschutz fest | bestehende Schreibschutz-Tests | weiterhin `0` Status-Knöpfe (Regression) |
| 4 | Gesamtlauf | `python3 -m pytest definitions/app/tests -q` | alle Tests grün; `rg -n '"Offen"' definitions/app/tests` enthält keine verbliebene Altannahme „Offen ist verboten" |

**Moli-Szenarien (tester):** S1 Aufgabe in Klärung → Detail → „Offen" → Status Offen, `phase: 2 Planung`, `owner` unverändert · S2 Aufgabe abgeschlossen → „Offen" → wieder weiterführbar · S3 Welle in Klärung → „Offen" → `status: Offen`, kein `phase` · S4 Doppelklick auf „Offen" → genau eine Schreibung · S5 Fehlerfall (API 403/500) → Fehlermeldung, kein Zustandswechsel · S6 `freigabe`-Feld bleibt unverändert. Test-Bundle `/tmp/opencode/moli-bundle`, nie `/content/pmTool/wissen`.

### Reihenfolge A53

A53-P1 → (A53-P2 ‖ A53-P3, disjunkte Testdateien) → A53-P4. A53-P3 teilt `detail.js` mit A50-P1/A50-F3 und wird erst nach deren Abschluss vergeben.
