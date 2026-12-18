---
type: Task
title: "A64: Übersicht zeigt nur Aufgaben"
description: "Die Übersichtstabelle listet ausschließlich Aufgaben (type: Task); Wellen, Tagesplan, Technische Spec, User Stories, Features und Dateien ohne Titel (Session-Logs) erscheinen dort nicht mehr."
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: hoch
assigned_to: coder
feature: /features/okf-projekt-manager-spa.md
owner: ai
aktuell: ""
freigabe: true
---
# Ziel
Die Projektleitung hat im Screenshot der Übersicht (`/api/overview`) Einträge wie „Tagesplan“, „W2“, „W3“, „Technische Spec“ und mehrere Zeilen mit Titel „—“ beanstandet: Die Übersicht zeigt Dinge, die keine Aufgaben sind. Künftig soll die Übersichtstabelle ausschließlich Aufgaben (`type: Task`) anzeigen. Die Ansicht „Aufgaben“ zeigt bereits nur Aufgaben; die Übersicht wird auf denselben fachlichen Umfang eingeschränkt.

# Akzeptanzkriterien
- **AK-1 (Nur Aufgaben):** Die Tabelle der Übersicht zeigt ausschließlich Einträge mit `type: Task`. Wellen, Tagesplan, Technische Spec, User Stories, Features, Plan, Concept, Playbook und unbekannte Dateien ohne Titel (Session-Logs, `master-log.md`, Archiv-Logs) erscheinen nicht mehr in der Übersichtstabelle.
- **AK-2 (Übersicht funktioniert weiter):** Status-/owner-Filter, Suche, Wellen-Filter, Sortierung nach „zuletzt geändert“, Tagesplan-Block und SVG-Diagramm bleiben erhalten und funktionieren mit der eingeschränkten Liste. Die Spalte „Welle“ zeigt weiterhin die Wellen-Titel (nicht Pfade).
- **AK-3 (Begleitblöcke):** „Zuletzt geändert“ und „Offene Rückfragen (Klarung)“ bleiben sichtbar. Der planner legt fest und begründet, ob diese Blöcke weiter alle Einträge oder nur Aufgaben zeigen; Default ist, dass die gesamte Übersicht konsistent nur Aufgaben führt.
- **AK-4 (A62 bleibt, A63 entfällt):** Die Mehrfachauswahl aus A62 funktioniert für Aufgaben unverändert (Checkboxen, Aktionsleiste, Statuswechsel, Teilfehler, Meldungen mit „Aufgaben“). A63 („Bulk-Auswahl auf alle Übersichtseinträge erweitern“) ist durch diese Anforderung überholt und wird verworfen: Die Commits `0c6c039`, `2fae2d1` und `e52ed16` werden zurückgenommen, soweit sie Nicht-Aufgaben auswählbar machen bzw. Texte von „Aufgaben“ auf „Einträge“ umstellen. Kein Rückbau von A62-Funktionalität.
- **AK-5 (Keine Regression):** Die Ansichten „Wellen“, „Aufgaben“, „Projekt“, „Entscheidungen“ und „Feature List“ sowie Detailansicht und Schreibwege bleiben unverändert. Die API `/api/aufgaben` und `/api/wellen` behalten ihre Semantik.
- **AK-6 (Test/Doku):** TDD-Testfälle für die Filterung der Übersicht und die Begleitblöcke; die bestehenden Overview-/UI-Tests werden an die neue Übersichtssemantik angepasst. Doku in Technischer Spec, Feature-Übersicht, README, Projekt-Log und Entscheidungslog nachziehen.

# Kontext
- Der Screenshot vom 2026-12-18 (Chat der Projektleitung) zeigt die Übersicht mit 87 Einträgen, davon nur 63 Tasks: 2 Wellen, Tagesplan, Technische Spec, Plan, Concept, Playbook, 7 User Stories, 3 Features und 7 Dateien ohne Titel (Session-Logs, `master-log.md`, Archiv-Logs).
- Auf die PM-Rückfrage „Was soll die Übersicht künftig anzeigen?“ hat die Projektleitung im Chat ausdrücklich **„Nur Aufgaben (Tasks)“** gewählt.
- Der planner entscheidet über den Ansatz und begründet ihn: Filterung im Server (`overview.liste`/`/api/overview`) oder in der UI (z. B. `list.js` auf `typ === "Task"`), inklusive Auswirkung auf die Begleitblöcke und die Wellen-Titel. Single Source beachten; keine zweite Typenliste im JS, wenn sie sich vermeiden lässt.
- A63 (Commits `0c6c039`, `2fae2d1`, `e52ed16`) war freigegeben und teilweise umgesetzt (P1–P3), aber nicht zur Abnahme geführt; die Aufgabe wird durch A64 ersetzt und gestoppt.

# Fragen an die Projektleitung
Keine. Festgelegter Default: Die Übersichtstabelle zeigt nur `type: Task`; A62 bleibt, A63 wird zurückgenommen; die übrigen Ansichten bleiben unverändert.

# Freigabe
`freigabe: true` — ausdrücklicher Chat-Auftrag der Projektleitung vom 2026-12-18 (Antwort „Nur Aufgaben (Tasks)“ auf die PM-Rückfrage zum Screenshot der Übersicht). Die Master-Session trägt die Freigabe ein und protokolliert sie im Entscheidungslog. Keine Wellen-Zuordnung: die Aufgaben-Freigabe genügt (UND-Regel ohne Welle).

# Planung

## 1. Ansatzentscheidung: Filterung in der UI (`liste.js`), Server-API bleibt unverändert

Die Übersichtstabelle wird in der UI auf `typ === "Task"` eingeschränkt. `/api/overview` liefert weiterhin **alle** Punkte; `overview.py`, `server.py`, `/api/aufgaben` und `/api/wellen` bleiben in A64 unverändert (abgesehen von der A63-Rücknahme in P1).

**Begründung:**
- **Wellen-Metadaten bleiben ohne Zusatz-Request erhalten:** `/api/overview` speist neben der Tabelle auch den Wellen-Filter und die Titel der Spalte „Welle“ (`ermittleWellen`/`wellenTitel` in `liste.js`). Würde der Server `/api/overview` auf Tasks filtern, fehlten dort die Welle-Einträge; die UI müsste `/api/wellen` zusätzlich laden oder einen neuen Metadaten-Kanal einführen. Das bräche das Request-Budget (A31: genau ein `/api/overview`-Aufruf, `test_welle_spalte.py` T17) und die bestehende Wellen-Titel-Auflösung. Mit der UI-Filterung werden die Wellen-Metadaten **vor** der Filterung aus der Rohantwort gewonnen; Tabelle und Zusatzblöcke bekommen danach nur noch Tasks.
- **Minimalinvasiv und testverträglich:** Die serverseitige Listen-API bleibt ein generischer Bestand (`/api/overview` = alle Punkte, `/api/aufgaben` = Ordner `aufgaben/`, `/api/wellen` = Ordner `wellen/`). Bestehende Server-Vertragstests (`test_overview.py`, `test_api_lesen.py`, `test_schreibschuetzt_server.py`, `test_e2e.py` u. a.) bleiben gültig; geändert werden nur Übersichts-DOM-Tests, die bisher gemischte Typen in der Übersicht erwarteten.
- **Keine zweite Typenliste im JS:** Es gibt genau ein positives Kriterium `typ === "Task"`, gebündelt in der Hilfsfunktion `nurAufgaben(eintraege)` (Konstante `TYP_AUFGABE = "Task"` in `liste.js`, wie die API-Konvention `typ` bereits heute in `erstelleStatusZelle` verwendet). Es wird **keine** Aufzählung von Ausnahmetypen (Welle, Feature, Plan, …) im JS gepflegt. Wie bisher gilt: Frontmatter/API ist der Vertrag; `Task` ist der API-Typwert für Aufgaben.
- **Fehlerzustände bleiben erhalten:** `nurAufgaben` reicht Nicht-Arrays (`null`, Fehlerobjekt, Zahl) unverändert durch; `waehleAnzeige` meldet weiterhin Lade-/Formatfehler statt „Keine Einträge.“.

**Festgelegte Semantik der Übersicht:**
- **Tabelle `#tabelle`:** nur Einträge mit `typ === "Task"` (auch schreibgeschützte/Archiv-Aufgaben sind Tasks und bleiben als Zeile sichtbar, aber ohne Checkbox; unlesbare Dateien tragen `typ: "unbekannt"` und erscheinen daher nicht mehr in der Übersicht).
- **„Zuletzt geändert“ und „Offene Rückfragen“:** konsistent nur Aufgaben (Default laut Aufgabe). Beide Blöcke werden aus derselben gefilterten Aufgabenliste gespeist: Top 5 der zuletzt geänderten **Tasks**, Rückfragen nur Tasks mit Status `Klarung` (sonst weiterhin „Keine offenen Rückfragen.“).
- **Wellen-Filter und Spalte „Welle“:** Optionen und Titel stammen weiter aus der Rohantwort `/api/overview`; Aufgabenzeilen zeigen weiterhin Wellen-Titel statt Pfade. Die Wellen-Filterung arbeitet auf der Task-Teilmenge.
- **Tagesplan-Block/SVG:** unverändert aus `GET /api/file?path=sessions/tagesplan.md`, unabhängig vom Tabellenfilter.
- **Suche/Status-/owner-Filter/Sortierung:** wirken unverändert auf die gefilterte Aufgabenliste; die Suche nach einem ausgeblendeten Nicht-Task-Titel ergibt „Keine Treffer.“.
- **Andere Ansichten:** `ladeWellen()`/`ladeAufgaben()` wenden `nurAufgaben` nicht an; `/api/aufgaben` und `/api/wellen` behalten ihre Semantik.

**Umsetzungsskizze `liste.js`:**
- Neue exportierte Funktion `nurAufgaben(eintraege)`: `Array.isArray(eintraege) ? eintraege.filter((e) => e?.typ === TYP_AUFGABE) : eintraege` (Eingabe wird nicht mutiert).
- In `ANSICHTEN.uebersicht` Flag `nurAufgaben: true` (oder gleichwertig nur für `basis === "uebersicht"`); in `ladeListe(basis)`:
  1. `daten = await getJson(konfiguration.pfad)` (Rohantwort),
  2. `wellenProAnsicht.set(basis, Array.isArray(daten) ? ermittleWellen(basis, daten) : [])` **aus der Rohantwort** (Wellen-Titel/Filter bleiben gespeist),
  3. `eintraege = konfiguration.nurAufgaben ? nurAufgaben(daten) : daten`,
  4. `datenProAnsicht.set(basis, eintraege ?? null)`,
  5. Filter/Tabellen (`wendeFilterAn`) und `zeichneUebersichtZusatz(eintraege ?? null)` nutzen die gefilterte Liste; `return daten` bleibt die Rohantwort (Vertrag von `ladeListe` unverändert).
- `ergaenzeWellenBestand`: bleibt für die Übersicht praktisch inaktiv, weil `wellenBestandVollstaendig` beim Übersichts-Laden aus der Rohantwort gesetzt wird; die bestehende Logik wird nicht auf gefilterte Daten umgestellt. Ein Test sichert ab, dass beim Übersichts-Laden **kein** zusätzlicher `/api/wellen`-Request entsteht.

## 2. Rücknahme von A63

A63 wird vollständig zurückgenommen, soweit sie von A62 abweicht; A62 bleibt funktional unverändert (Checkboxen nur für Tasks, Meldungen „Aufgabe/Aufgaben“, `aria-label` „Aufgabe … auswählen“).

**Methode:** Gezielte manuelle Rücknahme der A63-Hunks auf den Stand `84636b7` (letzter A62-Doku-Commit) statt `git revert` über die drei Commits. Begründung: (a) im Arbeitsbaum liegen bereits uncommittete Doku-/Status-Änderungen (u. a. A63-Aufgabendatei, `technische-spec.md`, `w2.md`, `sessions/log.md`), die nicht mit einem Revert-Commit kollidieren sollen; (b) `d17fd0f` (A63 P4) enthält weitere A63-spezifische Tests in denselben Dateien; (c) A64 ändert `liste.js` unmittelbar danach ohnehin wieder, ein Revert-Commit-Paar wäre unnötiges Rauschen. Die Rücknahme wird als eigener Paket-Commit P1 dokumentiert.

**Betroffene A63-Commits und Dateien:**
- `0c6c039` (A63 P1): `definitions/app/overview.py` — `lesbar` aus `_eintrag` und `_nicht_lesbarer_eintrag` sowie alle `lesbar`-Docstrings entfernen; `definitions/app/tests/test_lesbar_server.py` löschen (reine A63-Testdatei).
- `2fae2d1` (A63 P2): `definitions/app/static/js/liste.js` — `istAuswahlfaehig` zurück auf `eintrag?.typ === "Task" && eintrag?.schreibgeschuetzt !== true`; `aria-label` zurück auf `` `Aufgabe ${eintrag?.titel || KEINE_ANGABE} auswählen` ``; Kommentare „A63/alle Einträge“ → „A62/nur auswahlfähige Aufgaben“; `definitions/app/tests/test_mehrfach_status_ui.py` auf die A62-Version (19 Tests, Stand `84636b7`) zurücksetzen.
- `e52ed16` (A63 P3): `liste.js` — `erfolgsMeldung` zurück auf `Aufgabe`/`Aufgaben`, `fehlerMeldung` zurück auf `"Keine Aufgabe geändert."`, Kommentare/Docstrings zurück auf „Aufgaben“; die zugehörigen A63-Tests in `test_mehrfach_status_ui.py` entfallen mit dem Rücksetzen der Testdatei.
- `d17fd0f` (A63 P4, Testnachlauf): Die A63-spezifische Server-Schreibregressions-Sektion in `definitions/app/tests/test_meta.py` (Import `server`, `OHNE_TASK_STATUS`, `client`-Fixture, `test_a63_p4_t3_*`) entfernen, da sie ausschließlich den A63-Anwendungsfall „Schreiben auf Welle/Feature/Plan über Bulk-Auswahl“ absichert und A63 verworfen ist; die bestehenden Meta-Tests bleiben unverändert. (Falls der PM den Testblock behalten will: er ist test-only und schadet nicht; der Plan empfiehlt Entfernung wegen eindeutiger A63-Bezeichnung.)
- **Nicht zurückzunehmen:** A62-Implementierung (`api.js`, `status_aktionen.js`, `detail.js`, `app.js`, `style.css`, `meta.py`, `server.py`) bleibt unangetastet.
- **Doku/Arbeitsbaum (nur Hinweis für P5/PM, nicht in P1 anfassen):** `wissen/aufgaben/a63-bulk-auswahl-alle-eintraege.md` (pausiert-Hinweis), `wissen/projekt/technische-spec.md` (Status `Geschlossen` statt `aktuell`), `wissen/wellen/w2.md` (Status `Geschlossen` statt `Offen`), `wissen/sessions/log.md` (Laufzeitprotokoll); `README.md` und `wissen/features/okf-projekt-manager-spa.md` vor dem Doku-Commit auf verbliebene A63-P5-Texte prüfen (im Arbeitsbaum derzeit nicht mehr als A63-Änderung sichtbar). Die Statusänderungen in `w2.md`/`technische-spec.md` sind fachlich nicht Teil von A63/A64, wurden aber von der Projektleitung am 2026-12-18 ausdrücklich **beibehalten** (Entscheidungslog) und sind nicht zurückzusetzen; `wissen/sessions/log.md` ist Laufzeitprotokoll und wird nicht redaktionell zurückgesetzt.
- **A62 bleibt grün:** Nach P1 müssen die wiederhergestellten 19 A62-Tests (`test_mehrfach_status_ui.py`) sowie `test_meta.py` grün sein; `lesbar` kommt in keiner Listen-API mehr vor.

## 3. Pakete (TDD: erst Testfälle, dann Umsetzung)

### Paket P1 – A63-Rücknahme (Code + Tests)
- **Priorität:** hoch
- **Abhängigkeiten/Konflikt:** zuerst; **Konflikt mit P2** (`liste.js`) und **P3** (`test_mehrfach_status_ui.py`) → P2 und P3 erst nach P1. Keine Überschneidung mit P4/P5.
- **Betroffene Dateien:** `definitions/app/overview.py`, `definitions/app/static/js/liste.js` (nur A63-Hunks), `definitions/app/tests/test_mehrfach_status_ui.py` (Rücksetzen auf `84636b7`), `definitions/app/tests/test_meta.py` (A63-Block entfernen), `definitions/app/tests/test_lesbar_server.py` (löschen), `definitions/app/tests/test_overview.py` (kleiner Vertragstest „kein `lesbar`“).
- **Ziel:** A62-Baseline wiederherstellen; additiv eingeführtes `lesbar` vollständig entfernen; Meldungen/`aria-label`/Kommentare wieder „Aufgabe/Aufgaben“; A63-Tests entfernen.
- **Testfälle (TDD):**
  - **P1-T1 (AK-4, Server):** In `test_overview.py` (oder direkt dort ergänzt): gemischtes tmp-Bundle; `/api/overview`, `/api/aufgaben`, `/api/wellen` liefern je Listeneintrag **kein** Feld `lesbar` (weder bei lesbaren noch bei unlesbaren Einträgen); `hinweis: "nicht lesbar"` und `schreibgeschuetzt` bleiben unverändert. (Rot gegen HEAD mit `lesbar`, grün nach Rücknahme.)
  - **P1-T2 (AK-4, UI-Auswahl A62):** `test_mehrfach_status_ui.py` (19 A62-Tests) grün: Checkboxen nur für `typ === "Task"` ohne `schreibgeschuetzt: true`; `aria-label` „Aufgabe <Titel> auswählen“; Erfolgsmeldung „2 Aufgaben auf „Geschlossen“ gesetzt.“ bzw. „1 Aufgabe auf „Offen“ gesetzt.“; Totalausfall „Keine Aufgabe geändert.“.
  - **P1-T3 (AK-4, A63-Tests weg):** `test_lesbar_server.py` existiert nicht mehr; `test_mehrfach_status_ui.py` enthält keine `A63`/`Eintrag`-Meldungstests mehr (38 → 19 Tests); `test_meta.py` ohne A63-P4-Block; bestehende Meta-Tests grün.
  - **P1-T4 (AK-4, keine `lesbar`-Reste):** Statische Suche/Test: `definitions/app/overview.py` und `definitions/app/static/js/liste.js` enthalten keinen `lesbar`-Bezug mehr (außer ggf. historischen Kommentar? Nein, entfernen); `git grep "lesbar" definitions/app/` liefert keine A63-Treffer mehr.
- **AK-Bezug:** AK-4, AK-6 (Testbereinigung).

### Paket P2 – Übersichts-Filter „nur Aufgaben“ und neue TDD-Tests
- **Priorität:** hoch
- **Abhängigkeiten/Konflikt:** benötigt P1 (saubere `liste.js`-Basis); **Konflikt mit P1** (`liste.js`) → nicht parallel; **keine Dateiüberschneidung mit P3** (P2 ändert nur `liste.js` und legt neue Testdatei an; P3 ändert bestehende Testdateien) → nach P1 parallel zu P3 möglich, empfohlen aber P2 → P3 für grüne Verifikation.
- **Betroffene Dateien:** `definitions/app/static/js/liste.js`, neue `definitions/app/tests/test_uebersicht_nur_aufgaben.py` (DOM-Harness aus `dom_helfer.py`, eigenes Seiten-/Fetch-Gerüst; keine neue Testkopie von `MINI_DOM`).
- **Ziel:** `nurAufgaben(eintraege)` und Filterung der Übersicht (Daten, Begleitblöcke, Filter) mit unveränderter Wellen-Metadatenquelle und ohne Zusatz-Request. Keine Änderung an `overview.py`/`server.py`/`app.js`/`detail.js`/`api.js`/`style.css`.
- **Testfälle (TDD, zuerst rot schreiben):**
  - **P2-T1 (AK-1, reine Funktion):** `nurAufgaben` behält nur `typ === "Task"` (Task mit/ohne Kennung, schreibgeschützter Task bleibt enthalten); entfernt `Welle`, `Feature`, `Plan`, `Concept`, `Playbook`, `Tagesplan`, `Specification`, `User Story`, `unbekannt`, fehlendes/leeres `typ` und Dateien ohne Titel; mutiert die Eingabe nicht; `null`, `{}`, `42` werden unverändert durchgereicht (Fehlerpfad).
  - **P2-T2 (AK-1, Tabelle):** DOM-Übersicht mit gemischter `/api/overview`-Antwort (Tasks, Welle `W2`, `W3`, Tagesplan, Technische Spec, User Stories, Features, `unbekannt`-Logs ohne Titel, schreibgeschützte Task): `tr[data-path]` in `#tabelle` enthält **nur** Task-Pfade; Nicht-Tasks fehlen vollständig; schreibgeschützte Task-Zeile bleibt ohne Checkbox; keine Nicht-Task-Checkboxen.
  - **P2-T3 (AK-3, Begleitblöcke):** „Zuletzt geändert“ (`#uebersicht-zuletzt`) zeigt nur Tasks, absteigend nach `zuletzt_geaendert` (Top 5), auch wenn ein Nicht-Task neuer ist; „Offene Rückfragen“ (`#uebersicht-klarung`) zeigt nur Tasks mit `status: "Klarung"`, Nicht-Task-Klarungen erscheinen nicht; ohne Task-Klarung bleibt „Keine offenen Rückfragen.“; beide Blöcke bleiben sichtbar.
  - **P2-T4 (AK-2, Wellen-Metadaten/Titel):** Rohantwort enthält Welle `wellen/w2.md` (Titel „W2“) und Task mit `welle: "wellen/w2.md"`; Tabelle zeigt beim Task den Titel „W2“ (Tooltip Pfad), `#filter-welle` enthält Option „W2 (wellen/w2.md)“; beim Laden der Übersicht entsteht **kein** `/api/wellen`-Request (nur `/api/overview`; Tagesplan-`/api/file` höchstens wie bisher, wenn Container vorhanden).
  - **P2-T5 (AK-2, Filter/Suche/Tagesplan):** Mit gemischter Antwort wirken Status-/owner-/Wellenfilter und Suche nur auf Tasks; Suche nach einem ausgeblendeten Nicht-Task-Titel (z. B. „W2“/„Technische Spec“) ergibt „Keine Treffer.“ und keine Tabelle; Reset stellt die Task-Gesamtmenge her; Tagesplan-Block/SVG wird weiterhin aus `/api/file?path=sessions/tagesplan.md` gezeichnet; Übersicht mit nur Nicht-Tasks zeigt „Keine Einträge.“ (kein Fehler).
  - **P2-T6 (AK-5, Andere Ansichten/API unverändert):** `GET /api/overview` liefert serverseitig weiterhin gemischte Einträge (Server-Filter findet nicht statt); `/api/aufgaben`/`/api/wellen` bleiben semantisch gleich; `ladeWellen()` rendert Wellen, `ladeAufgaben()` rendert alle Einträge der Aufgabenantwort (auch einen unlesbaren Eintrag mit `typ: "unbekannt"`), `filtereEintraege` filtert weiter typübergreifend.
  - **P2-T7 (AK-1/AK-5, Fehlerfälle):** `null`/`{}`/`42` auf `/api/overview` ergeben weiterhin Lade-/Formatfehler in Tabelle und Begleitblöcken (nicht „Keine Einträge.“); leere Liste oder nur Nicht-Tasks ergibt „Keine Einträge.“; kein zusätzlicher Request.
  - **P2-T8 (AK-4, Auswahl-Interplay):** Gemischte Übersicht nach Filter: Nur nicht geschützte Tasks haben Checkboxen; Checkbox/Aktionsleiste/Auswahlzähler funktionieren unverändert (A62), ausgeblendete Nicht-Tasks können nie ausgewählt werden und erscheinen nicht in `#uebersicht-zuletzt`/`#uebersicht-klarung`; `istAuswahlfaehig` bleibt auf Task beschränkt.
- **AK-Bezug:** AK-1, AK-2, AK-3, AK-4, AK-5, AK-6 (Testfälle).

### Paket P3 – Bestehende UI-/DOM-Tests an die neue Übersichtssemantik anpassen
- **Priorität:** mittel
- **Abhängigkeiten/Konflikt:** benötigt P1 (restaurierte `test_mehrfach_status_ui.py`); fachlich P2 (Erwartungen werden grün, sobald P2 umgesetzt ist). **Konflikt mit P1** (`test_mehrfach_status_ui.py`) und **keine Überschneidung mit P2** (andere Testdateien) → nach P1; parallel zu P2 möglich (Red-Phase), empfohlen P2 → P3. Keine Produktdatei-Änderung.
- **Betroffene Dateien:** `definitions/app/tests/test_suche.py`, `definitions/app/tests/test_welle_spalte.py`, `definitions/app/tests/test_mehrfach_status_ui.py`, `definitions/app/tests/test_arbeitsstand_ui.py`, `definitions/app/tests/test_freigabe_ui.py`, `definitions/app/tests/test_welle_zuordnung.py`; nur Regression (unverändert ausführen): `test_uebersicht_tagesplan.py`, `test_liste.py`, `test_e2e.py`, `test_api_lesen.py`, `test_overview.py`, `test_schreibschuetzt_server.py`.
- **Ziel:** Fixtures auf gültige API-Typen (`Task`/`Welle`) bringen und Erwartungen an die Übersicht ohne Nicht-Tasks anpassen, ohne A62-Verhalten oder andere Ansichten abzuschwächen.
- **Testfälle/Anpassungen (TDD, zuerst rot gegen P2):**
  - **P3-T1 (`test_suche.py`, AK-1/AK-2/AK-3):** `SUCH_EINTRAEGE`/`DOM_EINTRAEGE` von `"typ": "Aufgabe"` auf `"typ": "Task"` umstellen (API-Vertrag; reine Filterlogik bleibt typübergreifend) und den XSS-Fixtures in T22 `typ: "Task"` ergänzen; Übersichts-Erwartungen schließen die Welle `wellen/w1.md` aus (T16/T17/T18/T19); T20 prüft explizit: „Zuletzt geändert“ und „Offene Rückfragen“ bleiben von der Suche unberührt, führen aber nur Tasks (kein W1, keine Wellen-Klarung).
  - **P3-T2 (`test_welle_spalte.py`, AK-2):** T1-Übersicht erwartet nur die Task-Zeilen (Welle `wellen/w2.md` nicht mehr als Tabellenzeile), prüft aber weiterhin die Wellen-Titel-Auflösung über die Rohantwort (Task mit `welle: WELLE_2` zeigt „W2“); T6/T14/T15/T17/T18 bleiben grün; T18-Erwartungen prüfen weiterhin Filter/Reset/Spalten.
  - **P3-T3 (`test_mehrfach_status_ui.py`, AK-4/AK-1):** Nach P1-Wiederherstellung: P4-T1 `zeilen` = `["aufgaben/a1.md", "aufgaben/a2.md", "aufgaben/archiv-a1.md"]` (Welle `wellen/w1.md` und `kaputt.md` fehlen), `zeilenMitBox` = `["aufgaben/a1.md", "aufgaben/a2.md"]`, `aria` = `["Aufgabe A1: Erste auswählen", "Aufgabe A2: Zweite auswählen"]`; P4-T3 `nachStatusFilter.sichtbar` = `["aufgaben/a1.md"]` (ohne Welle), restliche Auswahl-/Wellenfilter-Erwartungen unverändert; P5-T8 `zeilen` ohne Welle/kaputt; alle Meldungstexte bleiben „Aufgabe/Aufgaben“.
  - **P3-T4 (`test_arbeitsstand_ui.py`, `test_freigabe_ui.py`, `test_welle_zuordnung.py`, AK-5):** T17 (Arbeitsstand) erwartet in der Übersicht nur die Task-Zeile, Welle/Playbook fehlen; Wellenliste unverändert ohne Arbeitsstand. `test_freigabe_ui` T14 erwartet in Übersicht/Top-5 nur die Task-Zeile (Wellen-Marke bleibt ausschließlich in der Wellen-Ansicht). `test_welle_zuordnung` T31 `nachReset` nur Task-Pfade; Wellen-Filteroptionen/Wellen-Titel weiterhin vollständig aus Rohantwort; T28/T33 unverändert grün (Optionen aus Rohbestand, kein Extra-Request).
  - **P3-T5 (AK-6, Regression):** `test_uebersicht_tagesplan.py`, `test_liste.py`, `test_e2e.py`, `test_api_lesen.py`, `test_overview.py`, `test_schreibschuetzt_server.py`, `test_detail.py`, `test_static.py` bleiben grün; Detailansicht, Wellen-/Aufgaben-/Projekt-/Entscheidungen-/Feature-List-Ansichten und Schreibwege unverändert.
- **AK-Bezug:** AK-1, AK-2, AK-3, AK-4, AK-5, AK-6.

### Paket P4 – Moli-Szenariotest (tester)
- **Priorität:** hoch
- **Abhängigkeiten/Konflikt:** benötigt P2 und P3 (Code/Tests grün); keine Dateiänderung; parallel zu P5 (Doku) möglich.
- **Betroffene Dateien:** keine Produktdateien; Test-Bundle unter `/tmp/opencode/a64-tester` (niemals `wissen/`); Screenshots/JSON dort.
- **UI-Szenario (siehe unten):** gemischte Übersicht mit Tasks + Wellen W2/W3 + Tagesplan + Technische Spec + User Stories + Features + titellosen Session-Logs prüfen; Tabelle nur Tasks, Zusatzblöcke nur Tasks, Wellen-Spalte/Filter korrekt, Tagesplan sichtbar; A62-Bulk mit Aufgaben-Meldungen; Regressionen der anderen Ansichten.
- **AK-Bezug:** AK-1, AK-2, AK-3, AK-4, AK-5, AK-6.

### Paket P5 – Dokumentation und OKF-Pflege
- **Priorität:** niedrig
- **Abhängigkeiten/Konflikt:** nach grünem P2/P3 (und fachlich P1); kein Code-Konflikt; parallel zu P4 möglich.
- **Betroffene Dateien:** `README.md`, `wissen/features/okf-projekt-manager-spa.md`, `wissen/projekt/technische-spec.md`, `wissen/log.md`, `wissen/entscheidungen/log.md`, `wissen/aufgaben/a63-bulk-auswahl-alle-eintraege.md`, ggf. `wissen/aufgaben/a62-mehrfach-status-aenderung.md` (nur Verweis/Klarstellung, keine A62-Verhaltensänderung); keine Code-/Testdateien.
- **Ziel:** A63-Doku-Reste zurücknehmen (A62 wieder „nur Aufgaben“, Meldungen „Aufgaben“, kein `lesbar`), A64 dokumentieren (Übersichtstabelle/„Zuletzt geändert“/„Offene Rückfragen“ nur `type: Task`; Filter in der UI; `/api/overview` bleibt generischer Bestand; `/api/aufgaben`/`/api/wellen` unverändert; Wellen-Metadaten aus Rohantwort), Entscheidung „UI-Filter statt Server-Filter“ im Entscheidungslog festhalten, A63 als verworfen/pausiert verlinken; die Statusänderungen (`wissen/wellen/w2.md`, `wissen/projekt/technische-spec.md`) sind von der Projektleitung am 2026-12-18 bestätigt und bleiben bestehen.
- **Testfälle/Doku-Prüfung:** Textbeleg in README/Feature/Technischer Spec/Projekt-Log/Entscheidungslog; keine verbleibende Aussage „A63 erweitert auf Einträge“/`lesbar`-Feld in der Doku; A62-Doku wieder „Aufgaben“; Links auf A64/A63 konsistent; `wissen/aufgaben/index.md` ggf. prüfen; keine Code-/Teständerung.
- **AK-Bezug:** AK-3 (dokumentierter Default), AK-4 (A63-Rücknahme), AK-6.

## 4. Zuordnung der Akzeptanzkriterien und Aufgabe-Testfälle

- **AK-1 (Nur Aufgaben):** P2-T1/T2/T7 + P3-T1..T4.
- **AK-2 (Übersicht funktioniert weiter):** P2-T4/T5 + P3-T2/T4/T5 + P4.
- **AK-3 (Begleitblöcke):** P2-T3/T5 + P4.
- **AK-4 (A62 bleibt, A63 entfällt):** P1-T1..T4 + P2-T8 + P3-T3 + P4-Szenario Schritt 3.
- **AK-5 (Keine Regression):** P1-T1..T4 + P2-T6 + P3-T5 + P4-Szenario Schritt 4.
- **AK-6 (Test/Doku):** alle Pakete; Doku-Nachweis P5.

## 5. Konflikte, Parallelität und Risiken

- **Sequenz:** P1 → P2 → P3 → (P4 ∥ P5). P1 und P2 teilen `liste.js` (zwingend nacheinander); P1 und P3 teilen `test_mehrfach_status_ui.py` (P3 erst nach P1). P2 (neue Testdatei, `liste.js`) und P3 (bestehende Testdateien) haben keine Dateiüberschneidung und dürfen nach P1 parallel laufen; wegen der TDD-Red-Phase wird die Reihenfolge P2 → P3 empfohlen. P4/P5 benötigen P2+P3 und dürfen parallel zueinander laufen.
- **Keine Serveränderung in A64:** `/api/overview`, `/api/aufgaben`, `/api/wellen`, `overview.py`, `server.py`, `meta.py` bleiben unverändert (außer A63-Rücknahme `lesbar` in P1); damit entfällt jede API-/Doku-Bruchstelle außer der Testanpassung an die Übersichtssemantik.
- **Bekannte Nebenwirkung (dokumentieren):** Unlesbare Dateien (`typ: "unbekannt"`) erscheinen nicht mehr in der Übersichtstabelle, auch wenn sie unter `aufgaben/` liegen; die Ansicht „Aufgaben“ bleibt unverändert. Dies folgt direkt aus AK-1 (nur `type: Task`).
- **Arbeitsbaum-Hinweis:** A63-Doku-Reste (falls vorhanden) sind vor dem Doku-Abschluss zu prüfen; die zwischenzeitlichen Statusänderungen `wissen/wellen/w2.md`/`wissen/projekt/technische-spec.md` sind von der Projektleitung am 2026-12-18 auf erneute Rückfrage **zurückgesetzt** worden (W2 `Offen`, Technische Spec `status: aktuell`); `wissen/sessions/log.md` nicht redaktionell zurücksetzen. Keine Löschung außer der von A63 neu angelegten `test_lesbar_server.py` (in P1 ausdrücklich beauftragt).
- **Keine neuen Abhängigkeiten, kein `innerHTML`;** weiterhin Vanilla JS und `dom_helfer.py`.

## 6. UI-Szenario für `tester` (Moli)

Voraussetzung: eigene Flask-Instanz mit Test-Bundle unter `/tmp/opencode/a64-tester` (nie `wissen/`), konfiguriert mit:
- mindestens 3 Aufgaben (`typ: Task`, verschiedene Status, eine mit `welle: wellen/w2.md`, eine `Klarung`, eine schreibgeschützte Archiv-Aufgabe),
- Wellen `wellen/w2.md` (Titel „W2“), `wellen/w3.md` (Titel „W3“),
- `sessions/tagesplan.md` mit gültigem Tagesplan, `projekt/technische-spec.md`, `projekt/plan.md`, `projekt/concept.md`, `projekt/playbook.md`, mindestens 2 User Stories, mindestens 2 Features sowie `sessions/log.md`/`log-2.md` und eine Datei ohne Frontmatter-Titel (die in der alten Übersicht als „—“ erschienen).

Schritte:
1. `#/uebersicht` öffnen: Tabelle zeigt **nur** Aufgaben (Anzahl = Task-Anzahl der Testdaten); W2, W3, Tagesplan, Technische Spec, User Stories, Features, Plan/Concept/Playbook und titellose Logs erscheinen **nicht** in der Tabelle. Spalte „Welle“ zeigt bei der Task mit Zuordnung „W2“ (nicht Pfad), Wellen-Filter enthält W2/W3; Tagesplan-Block/SVG ist sichtbar; URL-Hash `#/uebersicht`.
2. „Zuletzt geändert“ und „Offene Rückfragen“ prüfen: beide zeigen ausschließlich Aufgaben; die nicht-Task-Klarung fehlt im Rückfragen-Block, die Task-Klarung ist dort mit Detail-Link gelistet; Top 5 enthält keine Welle/Feature/Tagesplan-Zeile.
3. Filter/Suche/Welle: Status- und owner-Filter sowie Suche auf Aufgaben testen; Suche nach „W2“/„Technische Spec“ ergibt „Keine Treffer.“ (keine Nicht-Task-Treffer); Wellenfilter W2 zeigt nur passende Tasks, Tagesplan-Block bleibt; „Filter zurücksetzen“ stellt alle Tasks wieder her; kein zusätzlicher `/api/wellen`-Request beim reinen Übersichts-Laden (Netzwerk prüfen, falls möglich).
4. A62-Mehrfachauswahl: zwei Tasks markieren → Leiste „2 ausgewählt“ mit `Klarung`/`Geschlossen`/`Offen`/„Auswahl aufheben“; `Geschlossen` klicken → zwei sequenzielle `POST /api/meta` mit `{path, status}` (kein `freigabe`), Erfolgsmeldung „2 Aufgaben auf „Geschlossen“ gesetzt.“ (nicht „Einträge“); Auswahl geleert; Reload zeigt Status; schreibgeschützte Task hat keine Checkbox.
5. Regression/andere Ansichten: `#/wellen` zeigt Wellen W2/W3 (weiterhin alle), `#/aufgaben` zeigt Aufgaben, `#/projekt`, `#/entscheidungen`, `#/features` unverändert; Detailansicht einer Aufgabe/Welle mit Statusknöpfen funktioniert; keine Checkboxen/Aktionsleiste außerhalb der Übersicht; keine Nicht-Task-Zeilen, keine JS-Konsolenfehler.
6. Optionaler Leerfall: Test-Bundle mit ausschließlich Nicht-Tasks (nur Wellen/Tagesplan/Features) → Übersichtstabelle zeigt „Keine Einträge.“, Begleitblöcke weiter sichtbar („Keine offenen Rückfragen.“), Tagesplan-Block funktioniert; kein Formatfehler.

## 7. Offene Fragen und Defaults

Keine offenen Fragen. Festgelegte Defaults: (a) Filterung in der UI (`liste.js`), Server-API bleibt unverändert; (b) Tabellenfilter, „Zuletzt geändert“ und „Offene Rückfragen“ zeigen konsistent nur `type: Task`; (c) Wellen-Metadaten/Filter/Spaltentitel kommen aus der Rohantwort `/api/overview`; (d) A63 wird samt `lesbar`, Auswahlregel, Meldungstexte und A63-Tests zurückgenommen; A62 bleibt unverändert; (e) keine zweite Typenliste im JS, nur ein positives `typ === "Task"`-Kriterium in `nurAufgaben`.

# Verlauf
- 2026-12-18 (planner): TDD-Plan P1–P5 erstellt — Ansatzentscheidung **UI-Filterung in `liste.js`** (Server/APIs unverändert, Wellen-Metadaten aus Rohantwort, Begleitblöcke konsistent nur Aufgaben), Rücknahme A63 (`0c6c039`, `2fae2d1`, `e52ed16`, Testnachlauf `d17fd0f`: `lesbar` weg, `istAuswahlfaehig`/Meldungen zurück auf A62, `test_lesbar_server.py` löschen, A63-Tests entfernen), neue Tests in `test_uebersicht_nur_aufgaben.py`, Anpassung bestehender UI-Tests, Moli-Szenario und Doku-Paket. `task_status: geplant`, `phase: 3 Freigabe`, `aktuell: ""`; keine Code-/Doku-Änderung außerhalb dieser Aufgabe. Nächster Schritt: Freigabe-/Beauftragungsentscheidung des PM; Umsetzung P1 → P2 → P3 → (P4 ∥ P5).
- 2026-12-18 (coder): P1–P3 umgesetzt (TDD: neue Tests zuerst rot, danach grün). P1 `19b2930`: A63-Rücknahme — `lesbar` aus `overview.py` entfernt, `liste.js`/`test_mehrfach_status_ui.py`/`test_meta.py` auf A62-Stand `84636b7` zurückgesetzt, `test_lesbar_server.py` gelöscht, Vertrags-/Resttest in `test_overview.py`. P2 `4b2d75d`: `nurAufgaben` in `liste.js`; Übersicht filtert Tabelle/„Zuletzt geändert“/„Offene Rückfragen“ auf `typ === "Task"`, Wellen-Metadaten aus Rohantwort ohne Zusatz-Request; neue `test_uebersicht_nur_aufgaben.py` (17 Tests). P3 `123c5d3`: bestehende UI-/DOM-Tests (`test_suche.py`, `test_welle_spalte.py`, `test_mehrfach_status_ui.py`, `test_arbeitsstand_ui.py`, `test_freigabe_ui.py`, `test_welle_zuordnung.py`) an die neue Übersichtssemantik angepasst. Fokus-Testlauf: 609 passed, 0 failed.
- 2026-12-18 (PM): Statusänderungen `wissen/wellen/w2.md` (`Offen` → `Geschlossen`) und `wissen/projekt/technische-spec.md` (`aktuell` → `Geschlossen`) wurden zwischenzeitlich als „beibehalten“ notiert; auf erneute Rückfrage im A64-Chat hat die Projektleitung **beide zurückgesetzt** (W2 `Offen`, Technische Spec `status: aktuell`, Commit folgt). P5 übernimmt diesen Stand und dokumentiert ihn. Keine offenen Fragen mehr.
- 2026-12-18 (reviewer): **FREIGEGEBEN** — keine kritischen oder mittleren Befunde. Drei niedrige Hinweise (nicht blockierend): `istAuswahlfaehig` in `liste.js` nutzt das Literal `"Task"` statt `TYP_AUFGABE`; ungenutzte Testvariable `zuletztTexte` in `test_uebersicht_nur_aufgaben.py`; Hinweis zur entfallenen `test_meta.py`-Regression (planmäßig, durch P1-Rücknahme). Tests: Fokuslauf 609 passed, Nachbartests 431 passed, 0 failed.
- 2026-12-18 (tester): **Moli-Szenario BESTANDEN** (6/6 Schritte, 0 Produktfehler) — Tabelle/„Zuletzt geändert"/„Offene Rückfragen" nur Aufgaben, Wellen-Spalte/Filter korrekt, Tagesplan-Block/SVG sichtbar, A62-Bulk mit Aufgaben-Meldungen, andere Ansichten unverändert, Leerfall geprüft, keine Schreibzugriffe in `wissen/`. Test-Bundle `/tmp/opencode/a64-tester`. Hinweis: Suche „W2" liefert Tasks mit Welle W2 (bestehende Suchsemantik), keine Nicht-Task-Zeile.
- 2026-12-18 (Projektleitung, Chat): A62 von der Projektleitung abgenommen und abgeschlossen (`124c74a`); die Statuswerte `wissen/wellen/w2.md` (`Offen`) und `wissen/projekt/technische-spec.md` (`status: aktuell`) sind zurückgesetzt (`5be3b33`, das frühere „beibehalten" ist überholt und im Entscheidungslog vermerkt). A63 wurde im Chat **abgeschlossen (verworfen)** — durch A64 ersetzt, Umsetzung in A64 zurückgenommen.
- 2026-12-18 (documenter): **P5 umgesetzt** — README (Übersicht zeigt nur Aufgaben, A62-Bulk nur Aufgaben, A63 zurückgenommen), Feature `okf-projekt-manager-spa.md` (A64 umgesetzt/zur Abnahme, A63 verworfen, A62 abgeschlossen), Technische Spec (Listen-API: `/api/overview` generisch, UI filtert auf `type: Task`), Projekt-Log, Entscheidungslog, A63-/A64-Aufgaben und `wissen/aufgaben/index.md` aktualisiert. Status: `task_status: zur Abnahme`, `phase: 7 Dokumentation`, `aktuell: ""`. Doku-/Nahtests: `test_features.py`, `test_static.py`, `test_tagesplan_doku.py`, `test_graphify_doku.py` und `definitions/tools/tests/` → **791 passed, 2 failed** — beide Fehlschläge außerhalb der Doku und durch den geänderten Tagesplan des Masters bedingt (`test_tagesplan_bestand.py::test_t1_blocker_und_parallelitaet_abgebildet`: Schritt A53 P3 fehlt; `test_verteilung.py::test_t10_dev_repo_verify_gruen` folgt daraus, `verify.sh` Abschnitt 4). Offene Punkte: die drei niedrigen Review-Hinweise (nicht blockierend) und der Tagesplan-Test (nicht A64-Scope).
- 2026-12-18 (Projektleitung, Chat): **abgenommen** — `task_status: abgeschlossen`, `phase: 8 Abgeschlossen`, `aktuell: ""`. Die drei niedrigen Review-Hinweise bleiben als optionale Nacharbeit notiert; sie blockieren die Abnahme nicht.
