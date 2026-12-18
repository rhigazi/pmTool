# Entscheidungslog

Alle Projektentscheidungen, neueste zuerst. Format: `## YYYY-MM-DD: Titel` mit **Entscheidung**, **Begründung** und **Auswirkung**.
## 2026-12-18: A63 abgeschlossen (verworfen, durch A64 ersetzt)
- **Aufgabe:** [A63](/aufgaben/a63-bulk-auswahl-alle-eintraege.md) / [A64](/aufgaben/a64-uebersicht-nur-aufgaben.md)
- **Entscheidung:** Die Projektleitung hat im Chat entschieden, A63 abzuschließen (verworfen). `task_status: abgeschlossen`, `phase: 8 Abgeschlossen`, `aktuell: ""`; A63 steht im [Aufgaben-Index](/aufgaben/index.md) unter „Abgeschlossene Aufgaben".
- **Begründung:** Mit „Übersicht zeigt nur Aufgaben (`type: Task`)" ist die Erweiterung der Mehrfachauswahl auf alle Einträge gegenstandslos; die Umsetzung wurde in A64 zurückgenommen (`19b2930`, `4b2d75d`, `123c5d3`). Ein pausiertes Duplikat neben A64 ist nicht nötig.
- **Auswirkung:** A63 bleibt als verworfene Aufgabe dokumentiert; A62 gilt unverändert (Auswahl nur für Aufgaben, Meldungen „Aufgabe/Aufgaben"). Durch den Abschluss ändert sich kein Code.

## 2026-12-18: A64 – Filterung der Übersicht in der UI (Präzisierung)
- **Aufgabe:** [A64](/aufgaben/a64-uebersicht-nur-aufgaben.md)
- **Entscheidung:** Die Einschränkung der Übersicht auf Aufgaben (`type: Task`) findet in der UI statt (`definitions/app/static/js/liste.js`, Funktion `nurAufgaben`, positives Kriterium `typ === "Task"`), nicht im Server: `/api/overview` liefert weiterhin alle nicht-reservierten Einträge, `/api/aufgaben` und `/api/wellen` bleiben unverändert. Tabellenfilter, „Zuletzt geändert" und „Offene Rückfragen (Klarung)" zeigen konsistent nur Aufgaben; Wellen-Metadaten für Wellen-Filter und Spalte „Welle" werden vor der Filterung aus derselben `/api/overview`-Antwort gewonnen (kein Zusatz-Request), der Tagesplan-Block/SVG bleibt unabhängig davon.
- **Begründung:** Eine Server-Filterung würde die Wellen-Metadaten aus `/api/overview` entfernen (die UI müsste `/api/wellen` zusätzlich laden — Bruch des Request-Budgets aus A31) und gültige Server-Vertragstests (`test_overview.py`, `test_api_lesen.py`, `test_e2e.py` u. a.) entwerten. Die UI-Filterung ist minimalinvasiv und hält `/api/overview` als generischen Bestand ehrlich. Es gibt keine zweite Typenliste im JS, nur das eine Kriterium `typ === "Task"`.
- **Auswirkung:** Dokumentiert in [Technische Spec](/projekt/technische-spec.md), [README.md](/README.md) und [Feature OKF Projekt-Manager](/features/okf-projekt-manager-spa.md); Nebenwirkung: unlesbare Dateien (`typ: "unbekannt"`) erscheinen nicht mehr in der Übersichtstabelle, die Ansicht „Aufgaben" bleibt unverändert. Review FREIGEGEBEN, Moli-Szenario BESTANDEN (6/6 Schritte).

## 2026-12-18: Statusänderungen W2 und Technische Spec zurückgesetzt
- **Aufgabe:** [A64](/aufgaben/a64-uebersicht-nur-aufgaben.md) (Arbeitsbaum-Hinweis)
- **Entscheidung:** Die Projektleitung hat im A64-Chat auf erneute Rückfrage entschieden, die zwischenzeitlichen Statusänderungen in `wissen/wellen/w2.md` (`status: Geschlossen`) und `wissen/projekt/technische-spec.md` (`status: Geschlossen`) **zurückzusetzen**: W2 steht wieder auf `Offen`, die Technische Spec wieder auf `status: aktuell`.
- **Begründung:** Es gab zwei widersprüchliche Chat-Antworten („behalten“ in der parallelen A63-Session vs. „Beide zurücksetzen“ im A64-Chat). Die Projektleitung hat auf ausdrückliche Rückfrage zum Widerspruch „Beide zurücksetzen“ bestätigt; frühere Commit `31dc90f` („beibehalten“) ist damit überholt.
- **Auswirkung:** Der alte Eintrag „Statusänderungen W2 und Technische Spec beibehalten“ ist überholt; A64 P5 dokumentiert den zurückgesetzten Stand, keine weitere Statusänderung an beiden Dateien.

## 2026-12-18: Statusänderungen W2 und Technische Spec beibehalten (überholt)
- **Aufgabe:** [A64](/aufgaben/a64-uebersicht-nur-aufgaben.md) (Arbeitsbaum-Hinweis)
- **Entscheidung:** Die Projektleitung hat auf PM-Rückfrage entschieden, die im Arbeitsbaum vorliegenden Statusänderungen in `wissen/wellen/w2.md` (`status: Offen` → `Geschlossen`) und `wissen/projekt/technische-spec.md` (`status: aktuell` → `Geschlossen`) **beizubehalten**.
- **Begründung:** Ausdrückliche Chat-Antwort der Projektleitung („behalten“); die Änderungen sind damit beabsichtigt und keine Altlast aus A63.
- **Auswirkung:** A64 P5 setzt die beiden Dateien nicht auf den Ausgangswert zurück; sie werden mit der A64-Doku übernommen.
- **Überholt:** Durch den neueren Eintrag „Statusänderungen W2 und Technische Spec zurückgesetzt“ (Projektleitung im A64-Chat) aufgehoben.

## 2026-12-18: A64 – Übersicht zeigt nur Aufgaben; A63 gestoppt
- **Aufgabe:** [A64](/aufgaben/a64-uebersicht-nur-aufgaben.md)
- **Entscheidung:** Die Projektleitung hat auf die PM-Rückfrage zum Screenshot der Übersicht („die Liste zeigt Aufgaben die keine Aufgaben sind“) entschieden: Die Übersicht zeigt künftig **nur Aufgaben** (`type: Task`). Wellen, Tagesplan, Technische Spec, User Stories, Features und Dateien ohne Titel (Session-Logs) erscheinen nicht mehr in der Übersichtstabelle. A63 (Bulk-Auswahl auf alle Übersichtseinträge erweitern) ist damit überholt und wird gestoppt; die bereits gepushten A63-Commits `0c6c039`, `2fae2d1` und `e52ed16` werden in A64 zurückgenommen. A64 wird mit `freigabe: true` ausdrücklich im Chat freigegeben.
- **Begründung:** Die Übersicht zeigte 87 Einträge, davon nur 63 Aufgaben; die übrigen Zeilen (Wellen, Tagesplan, Projektdateien, Logs) sind keine Aufgaben und tragen keinen sinnvollen Status/owner. Die Ansicht „Aufgaben“ filtert bereits korrekt auf `aufgaben/`. Die zuvor von der Projektleitung gewünschte Erweiterung der Bulk-Auswahl auf alle Einträge (A63) setzte voraus, dass Nicht-Aufgaben in der Übersicht stehen; mit „nur Aufgaben“ entfällt diese Grundlage. A62 (Bulk-Auswahl für Aufgaben) bleibt unverändert umgesetzt.
- **Auswirkung:** Neue Aufgabe A64 mit TDD-Planung; Filterung der Übersicht auf Tasks, Erhalt von Filtern/Suche/Wellenspalte/Tagesplan-Block, Rücknahme von A63 inklusive Rückkehr der Meldungstexte auf „Aufgaben“. A63 wird auf `pausiert` gesetzt und als überholt dokumentiert. Doku in Technischer Spec, README, Feature-Übersicht und Projekt-Log nachgezogen.

## 2026-12-18: A63 – Bulk-Auswahl auf alle Übersichtseinträge erweitern
- **Aufgabe:** [A63](/aufgaben/a63-bulk-auswahl-alle-eintraege.md)
- **Entscheidung:** Die Projektleitung hat auf PM-Rückfrage hin entschieden, die Mehrfachauswahl der Übersicht nicht auf `typ: Task` zu beschränken, sondern auf **alle lesbaren, nicht schreibgeschützten Einträge** (Wellen, Features, Plan, Concept, Playbook, Tagesplan, Logs) zu erweitern. Unlesbare Einträge und `schreibgeschuetzt: true` bleiben ohne Checkbox. Die Aufgabe wird als A63 angelegt und mit `freigabe: true` ausdrücklich im Chat freigegeben; A62s Auswahlregel wird ersetzt (superseded), Schreibweg, Meldungen und Teilfehler-Semantik bleiben unverändert.
- **Begründung:** Im `Offen`-Filter der laufenden App sind 15 Einträge sichtbar, davon kein Task — die A62-Bulk-Funktion war damit praktisch unsichtbar und die Projektleitung konnte die angezeigten „Tickets" nicht gebündelt schließen. `meta.setzen` akzeptiert bereits jede nicht reservierte `.md`-Datei und schreibt `status` ohne `task_status`; die Server-Schreibregeln müssen nicht geändert werden. Die Auswahlfähigkeit war eine UI-Design-Entscheidung (A62 AK-1/AK-2), keine technische Grenze.
- **Auswirkung:** Neue Aufgabe A63 mit TDD-Planung und eigenem Gate; additive Lese-Felder `lesbar` in den Listen-APIs, Änderung an `liste.js`/Tests, Doku-Nachzug in A62, README, Feature-Übersicht und Projekt-Log. `freigabe` bleibt Menschen-Recht (403), Datei-Sperren (409) und Schreibschutz (403) bleiben zweite Barriere. Keine neue Abhängigkeit, kein Batch-Endpunkt.

## 2026-12-17: A62 – Sequenzielle POST /api/meta-Aufrufe statt Batch-Endpunkt
- **Aufgabe:** [A62](/aufgaben/a62-mehrfach-status-aenderung.md)
- **Entscheidung:** Der Mehrfach-Statuswechsel in der Übersicht ruft `POST /api/meta` je ausgewählter Datei sequenziell aus `liste.js` auf und sendet nur `{ path, status }` (kein `freigabe`); ein Batch-Endpunkt in `server.py`/`meta.py` wird nicht gebaut. Einzige additive API-Änderung ist das Lese-Signal `schreibgeschuetzt` in den Listeneinträgen (`/api/overview`, `/api/aufgaben`, `/api/wellen`).
- **Begründung:** Atomarität gibt es nur je Datei (`meta.setzen` schreibt eine Datei atomar; eine gemeinsame Transaktion über mehrere Dateien existiert im Bundle nicht) — ein Batch-Endpunkt könnte Teilfehler nicht atomar verhindern und müsste eine eigene Rollback-/Teilresultat-Semantik erfinden, die die UI über Teilfehler je Aufgabe bereits abbildet. Die bestehenden Schutzverträge bleiben Single Source: Schreibschutz 403 (reservierte Dateien, Archiv, `freigabe`-Verbot), Session-Sperre 409, Status-Whitelist/Eingabeprüfungen 400 liegen unverändert in `server.py`/`meta.py`/`okf_bundle.py`; ein Batch-Endpunkt würde sie duplizieren oder verwässern. Die sequenziellen Aufrufe sind klein und wartbar (deterministische Reihenfolge, keine parallelen Schreibstöße), und die UI folgt beim `schreibgeschuetzt`-Signal weiterhin dem Server statt einer zweiten Namensliste im JS.
- **Auswirkung:** Teilfehler werden je Aufgabe gesammelt und klar als „geändert“/„nicht geändert“ mit Titeln gemeldet, die Liste bleibt stehen, kein falscher Erfolg; fehlgeschlagene Aufgaben bleiben ausgewählt. Der Server-403 bleibt zweite Barriere. Keine neuen Endpunkte oder Schreibverträge; Doku nachgezogen in [README.md](/README.md), [Feature OKF Projekt-Manager](/features/okf-projekt-manager-spa.md) und [Projekt-Log](/log.md).

## 2026-12-15: A39 ohne gemeinsame Testrunde abschließen — Test im nächsten Projekt
- **Aufgabe:** [A39](/aufgaben/a39-testrunde-readme-abschluss.md)
- **Kontext:** Die gemeinsame Testrunde S1–S16 mit der Projektleitung wurde vorbereitet (`docs/a39-testrunde.md`), aber nicht durchgeführt.
- **Entscheidung:** Die Projektleitung schließt A39 auf `abgeschlossen` (Geschlossen/erledigt) und testet das System beim nächsten neu angelegten Projekt; bei Fehlern wird A39 über den „Offen"-Knopf (A53) wieder geöffnet.
- **Begründung:** Der nächste echte Projektanlauf ist der aussagekräftigere Praxistest als eine separate Runde; die Prüfliste bleibt als Referenz erhalten.
- **Auswirkung:** A39 `task_status: abgeschlossen`, Phase 8, `aktuell` geleert; Tagesplan-Schritt 10 erledigt; README/Index/Lückenliste aktualisiert.
## 2026-12-15: Aufgaben einzeln abschließen und je Aufgabe pushen statt Gesamtlauf-Gate
- **Entscheidung:** Jede Aufgabe wird einzeln abgeschlossen und gemerkt: fokussierte TDD-Tests der Aufgabe plus direkt betroffene Nachbartests (bei geteilten Werkzeugen/Fixtures wie `verify.sh`, `setup.sh`, `session.py`, `tagesstart.py`), Review, Doku, Commit und **Push je Aufgabe**; danach `task_status: zur Abnahme` und Claim frei. Ein verpflichtender Gesamtlauf (Root-Suite + `verify.sh`) entfällt als Gate und blockiert keine Aufgaben; er läuft nur auf ausdrücklichen Auftrag bzw. bei Bedarf (z. B. vor einer Abgabe) und darf im Hintergrund laufen. Rote Befunde werden eigene Nacharbeiten.
- **Begründung:** Der Gesamtlauf dauert auf dieser Umgebung rund 30–35 Minuten und blockierte den Fortschritt; jede Aufgabe ist mit passendem Testring und Review ausreichend belegt, und der Push je Aufgabe sichert jeden grünen Stand sofort. Die Projektleitung hat die Zwei-Ebenen-Idee mit Integrations-Gate als zu aufwendig verworfen.
- **Auswirkung:** `AGENTS.md`, `definitions/AGENTS.md`, `docs/agents/aufgaben-lebenszyklus.md`, `definitions/docs/agents/aufgaben-lebenszyklus.md` und `wissen/projekt/phasen.md` angepasst; der Push je grüner Aufgabe ist der stehende Auftrag der Projektleitung (Entscheidung 2026-12-15).

## 2026-12-14: A53-P3 – „Offen“ normalisiert auch `pausiert`; Doku nachgezogen

- **Entscheidung:** Der Status-Knopf `Offen` in der Detailansicht setzt jede Datei mit `task_status` auf `task_status: offen` und eine vorhandene `phase` auf `2 Planung` — auch bei `task_status: pausiert`; ein Pausenvermerk entfällt damit bewusst. Ein Schutz für `pausiert` bliebe eine Aufgabe für `meta.py` (P1/P2), nicht für die UI. Doku-Drift zu den drei erlaubten UI-Status (`Klarung`, `Geschlossen`, `Offen`) wird in `README.md`, `docs/startprompt.md`, der Feature-Datei, `wissen/features.md`, Technischer Spec und US-5 nachgezogen.
- **Begründung:** `Offen` ist die ausdrückliche Rücksetzung an den Agenten; ein separater Sonderfall in der UI würde die bestehende generische Knopf-/Sperrlogik verzweigen. Die Pausiert-Semantik ist durch das Mapping bereits sichtbar (`pausiert` → UI `Offen` mit Hinweis) und wird hier als bewusste Folge dokumentiert.
- **Auswirkung:** `meta.py` und `detail.js` bleiben unverändert; R1 gilt mit `Klarung`, `Geschlossen`, `Offen`. Die Rücksetzung lässt `owner` und `freigabe` unberührt, `freigabe` bleibt 403.

## 2026-12-14: Chat-Freigabe der Projektleitung für A56-P7-Rest

- **Entscheidung:** Die Projektleitung hat im Chat „freigegeben" erteilt, nachdem der Master den P7-Rest (A56: `wissen/aufgaben/index.md`, A56-Eintrag in `wissen/features.md`, Zeile in `wissen/log.md`) und den P5-Nachtrag (Suchweg-Zeile im Startprompt, T5b) zur Umsetzung gestellt hatte. Beide Gates stehen bereits auf `freigabe: true` (Aufgabe A56 und Welle w3) — es war keine Feldänderung nötig; die Freigabe gilt für den Rest von A56 ohne neue Vollläufe und ohne Push.
- **Begründung:** Freigabe ist ein Menschen-Recht; die Chat-Freigabe wird protokolliert, damit die spätere Prüfung nicht bei einer unbelegten Beauftragung ansetzt.
- **Auswirkung:** A56 setzt P5–P8 im Hauptbaum um, nur fokussierte Tests; der zentrale Lauf 2 (Worktree `/tmp/opencode/lauf2`) bleibt ungestört, der Push macht der Master nach Grün.

## 2026-12-14: Suchweg Graphify/QMD gehört in jeden Startprompt

- **Entscheidung:** Jeder von `tagesstart.py` erzeugte Startprompt nennt verbindlich den Suchweg (Code → `graphify query|def|outline`, nach Änderungen `graphify update .`; Wissen → `python3 tools/qmd_wissen.py suche|frage`; `rg` nur Fallback) und verlangt im Abschlussbericht eine Zeile `Suchweg: …`. Die laufenden Sessions (A58, A51) wurden per Postfach nachgezogen.
- **Begründung:** Die Regel steht in `AGENTS.md`, aber die generierten Prompts nannten sie nicht — Master und Worker griffen deshalb zum `rg`-Fallback, obwohl Graph (6265 Knoten) und QMD-Index vorlagen. Eine Regel, die beim Sessionstart nicht im Prompt steht, wird nicht befolgt.
- **Auswirkung:** Nachtrag im A56-Paket P5 (neuer Testfall T5b: Prompt enthält die Suchweg-Zeile); Nachweis im Abschlussbericht je Session. Graph und Index werden nach jedem Wellen-Abschluss aufgefrischt.

## 2026-12-14: Datensicherung alle 15 Minuten per WIP-Snapshot

- **Entscheidung:** `tools/sicherung_wip.sh` (SOT `definitions/tools/`) sichert im 15-Minuten-Takt den Branch-Push und legt uncommittete Arbeit als WIP-Snapshot auf `refs/heads/sicherung/wip` ab; zusätzlich einmalige `tar.gz`-Kopie unter `/content/backups/`.
- **Begründung:** Uncommittete Arbeit laufender Sessions war bei einem Container-Reset verloren. `git stash create` sichert sie, ohne den Arbeitsbaum zu verändern oder WIP-Commits in die Merge-Historie zu schreiben. `.env`/`config.json` bleiben durch `.gitignore` außen vor.
- **Auswirkung:** WIP-Branch `sicherung/wip` wird bei jeder Sicherung erzwungen überschrieben (nur Notfall-Stand, kein Verlauf). Nach einem Neustart den Loop neu starten; Aufnahme in `start.sh` ist offen.

## 2026-12-14: main-Merge und Push nach grünem zentralem Lauf freigegeben

- **Entscheidung:** Die Projektleitung hat den Merge des Sicherungs-Branches `sicherung/tagesschluss-2026-12-13` nach `main` und den anschließenden Push ausdrücklich freigegeben (Chat). Der Vollzug erfolgt **einmal zentral** durch den Master, sobald `python3 -m pytest -q` und `bash definitions/verify.sh .` auf dem Branch-HEAD grün sind.
- **Begründung:** Damit ist die Git-Regel „kein Push/Merge nach `main` ohne ausdrücklichen Auftrag" erfüllt; der zentrale Lauf bleibt die technische Vorbedingung.
- **Auswirkung:** Bei Grün: `main` per fast-forward auf den Branch-HEAD, Sync-Commit, Push, danach A51 (Datei-Locks) beauftragbar. Bei Rot: kein Merge, Befund an die Projektleitung.

## 2026-12-14: A59 – Umsetzungsstand der dreischichtigen Regelstruktur (Referenz auf Q1/Q2)

- **Aufgabe:** [A59](/aufgaben/a59-agents-md-refactoring.md)
- **Kontext:** P1–P7 sind umgesetzt. Die Sachfragen sind bereits entschieden („A59 – Prüf-Stopp ist die Freigabestufe, Scope-Dateien nur für definitions/app und tools"): Planung **ist** der Prüf-Stopp, Scope-Dateien nur für `definitions/app/` und `tools/`. Offen war, wie die Umsetzung von der wörtlichen Planvorgabe abweicht und was tatsächlich gelöscht wurde.
- **Entscheidung:** Keine neue Sachfrage — festgehalten wird der umgesetzte Stand: Root-`AGENTS.md` **116 Zeilen** (byte-identischer Spiegel `definitions/AGENTS.md`), Scope-Dateien `definitions/app/AGENTS.md` (**52** Z.) und `definitions/tools/AGENTS.md` (**52** Z., Spiegel `tools/AGENTS.md`), **fünf** Detail-Dokumente `docs/agents/*.md` (SOT `definitions/docs/agents/`, Spiegel `docs/agents/`), Verteilung über `setup.sh`-Abschnitt `1b`, `verify.sh` prüft `docs/agents` als **Warnung** (Exit 0). Gelöscht wurden genau die vier geplanten Zeilen Z58, Z61, Z85, Z86. Belegt nach P6c (`13531a2`): **30** Struktur-/Regel-Tests grün (12 + 5 + 13) und **sieben** `cmp`-Paare byte-gleich (Root, `tools/AGENTS.md`, fünf `docs/agents`-Dokumente); Tester-Szenarien 1–8 bestanden.
- **Begründung:** Die drei begründeten Abweichungen sind erzwungen, nicht beliebig — SOT-Pfade `definitions/tools|app/AGENTS.md` (weil `setup.sh` nur aus `definitions/` liest), deutsche statt englischer Überschriften (testgepinnte Abschnitte `Code-Navigation (Graphify)`, `Fragen-Kanal`, `Session- & Master-Worker-Koordination`) und `docs/agents`-Prüfung nur als Warnung (Verify-Fixtures älterer Zielprojekte kennen das Verzeichnis nicht). Eine Pflichtprüfung hätte `test_verify_fallback.py`/`test_neues_projekt.py` rot gemacht.
- **Auswirkung:** Regeln und Befehle bleiben über Root-Kurzregel oder einzeiligen Trigger auffindbar (Nachweis über Token-Erhalt-Test T9). Doku nachgezogen in `README.md`, `definitions/README.md`, [Projekt-Log](/log.md), [Features](/features.md) und [Aufgaben-Index](/aufgaben/index.md). Offener Nebenfund bleibt der fehlende Unterbefehl `session.py aufraeumen` — inhaltlich inzwischen in der Root korrigiert (aufgeräumt wird über `session_abgleich.aufraeumen()`, eingebettet in `start` und `claim`; `start.sh` bleibt Best effort), ein echter Unterbefehl bleibt bei A50/A56.

## 2026-12-14: Keine Einzelgenehmigungen in Subagenten – Freigabe zentral durch den Master

- **Entscheidung:** Den Subagenten `planner` und `documenter` werden Shell-Befehle (`action: shell`) und dem `planner` zusätzlich Schreibzugriff (`action: edit`) **ohne Rückfrage** erlaubt (vorher `ask` bzw. `deny`). Der `reviewer` bleibt schreibgeschützt (`edit: deny`), darf aber Shell lesend nutzen (`shell: allow`, vorher `deny`).
- **Begründung:** Die Einzelabfragen blockierten die Arbeit (A60 fragte laufend für Shellbefehle); sie sind das falsche Steuerinstrument. Inhaltliche Freigaben laufen im Projekt ohnehin über Auftrag, Aufgaben-Gate (`freigabe: true`) und Master-Kontrolle. Die Rollen-Trennung bleibt inhaltlich: `reviewer` ändert nichts, `planner` schreibt nur die Aufgaben-Datei, `coder`/`documenter` setzen um.
- **Auswirkung:** `definitions/agents/{planner,reviewer,documenter}.md` und der installierte Spiegel `.opencode/agents/*` geändert; `.env`-Schutz (`read *.env` = deny) bleibt bestehen. Wirkt live nach Config-Reload, kein Neustart nötig.

## 2026-12-14: A60 – Tagesplan des Masters (Q1–Q6 entschieden)

- **Aufgabe:** [A60](/aufgaben/a60-tagesplan-master.md)
- **Entscheidung:** (Q1) rolling Datei `wissen/sessions/tagesplan.md`, Tagesschnitte neuester oben; (Q2) App nur als lesender Block in der Übersicht, letztes Paket; (Q3) Detailtiefe Aufgabe + Paket; (Q4) nur der Master schreibt den Plan; (Q5) Archivierung nach A58-Mechanik; (Q6) ausschließlich Tagesablauf, Wellen/Meilensteine bleiben separat.
- **Begründung:** Eine Datei mit Tagesschnitten ist per CLI und Git am einfachsten prüfbar und erbt die A58-Rotation; der Übersichtsblock ist billig, aber `overview.py` ist hot und kommt deshalb zuletzt. Aufgabe+Paket ist die Ebene, auf der Abhängigkeiten und Gates wirklich entschieden werden. Pflege durch den Master verhindert konkurrierende Schreiber.
- **Auswirkung:** `planner` erstellt die Feinplanung (TDD-Pakete) in der Aufgabe; Umsetzung erst nach `freigabe: true` der Projektleitung.

<!-- Dateien: `log.md` aktiv, Fortsetzungen `log-2.md`, `log-3.md` … (ebenfalls aktiv, werden gelesen); Archiv `archiv/log-<YYYY-MM>.md`, `-2.md` … (archiviert). Grenzen je Datei: Vorwarnung ab 250 KiB, Split ab 300 KiB — Split ≠ Archivieren. Der Tagesstart splittet mechanisch (ohne Flag), archiviert aber nur mit `--rotieren-bis <YYYY-MM-DD>` durch den Master nach bestätigtem Wellenabschluss (Standard: Trockenlauf-Bericht). Neue Einträge tragen zusätzlich `Aufgabe` und `Kontext` (Schema: `tools/log_schema.py`, Vorlage `definitions/wissen-vorlage/entscheidungen/log.md`); Korrekturen laufen als Revision — der alte Eintrag bleibt stehen und endet mit genau einer `Ersetzt durch:`-Zeile. Einträge sind Fundstellen: kurz halten, Details in der kanonischen Zieldatei verlinken; gelesen wird über QMD (`hole <dokument> --eintrag <anker>` liefert genau einen Abschnitt). Abschnitte werden beim Split/Archiv byte-identisch übernommen, stabil bleiben Datum und Kernsatz (QMD). -->

## 2026-12-14: Alle Subagenten auf DeepSeek V4.1 Flash umgestellt

- **Kontext:** Die Subagenten liefen auf `opencode/subq-savant-1.4-free`, der Hauptagent dagegen auf `opencode-go/deepseek-v4.1-flash`. Der Kommentar in `opencode.jsonc` behauptete bereits „DeepSeek V4.1 Flash Free", passte aber nicht zum Wert.
- **Entscheidung:** Projektleitung (Chat, 2026-12-14): alle Subagenten (`planner`, `coder`, `reviewer`, `tester`, `documenter`) und der Config-Default laufen auf `opencode-go/deepseek-v4.1-flash`. Die Modell-Referenz nutzt den echten Provider-Namen `opencode-go` (so listet die Modell-API ihn) statt des bisherigen Alias `opencode`.
- **Begründung:** Ein Modell für alle Rollen — einfachere Kosten-/Qualitätskontrolle, keine Rollen-Diskrepanz, konsistente Werte in Config, Agenten-Frontmatter und Doku.
- **Auswirkung:** Geändert in `definitions/agents/*.md`, `.opencode/agents/*.md`, `definitions/opencode.jsonc`, `opencode.jsonc`, `definitions/README.md` und `docs/startprompt.md`. Wirksam nach Neustart der Session (Agenten-/Config-Neuladen); laufende Subagenten behalten ihr altes Modell bis zum Neustart.

## 2026-12-14: OKF-Plugin (okf-knowledge-base) global installiert

- **Kontext:** Frage der Projektleitung, ob das „okf-Plugin" noch eingerichtet werden muss. Prüfung des offiziellen Pakets (`@inkeep/open-knowledge`, Repo `inkeep/open-knowledge-skills`) ergab: Das Plugin `okf` ist ein reines Skill-Paket (`plugin.json` + `SKILL.md`, keine Hooks, kein Linter-Code) — es entspricht 1:1 dem Skill `okf-knowledge-base`, der projektlokal bereits unter `.opencode/skills/` liegt.
- **Entscheidung:** Skill-Paket zusätzlich global für alle Sessions installieren: `npx skills add https://github.com/inkeep/open-knowledge-skills --skill okf-knowledge-base` → `~/.agents/skills/okf-knowledge-base` (gleicher Weg wie `definitions/setup.sh` Schritt 7). Keine Plugin-Registrierung in `~/.config/opencode/opencode.json` nötig — OpenCode lädt Skills aus `.agents`, `.claude` und `.opencode`.
- **Begründung:** Damit ist der Skill in jedem Verzeichnis verfügbar, ohne dass pro Projekt kopiert werden muss; Projekt- und Globalkopie sind byte-identisch und kollidieren nicht (OpenCode löst den Namen einfach auf).
- **Auswirkung:** Verifiziert per Testlauf in `/tmp` (Skill wird gelistet) und in `/content/pmTool` (keine Dublette). Die im Skill erwähnten **Schreibzeit-Warnungen** (`.ok/okf/*.schema.json`) stammen aus dem OpenKnowledge-Desktop-Linter, nicht aus dem Plugin — für OpenCode wäre dafür ein eigenes Plugin nötig (offen, nicht beauftragt).

## 2026-12-14: A59 – Prüf-Stopp ist die Freigabestufe, Scope-Dateien nur für definitions/app und tools

- **Aufgabe:** [A59](/aufgaben/a59-agents-md-refactoring.md)
- **Kontext:** A59 (AGENTS.md-Refactoring, Progressive Disclosure) stellte zwei Fragen: (Q1) reicht der Planungs-/Freigabeschritt als Prüf-Stopp vor dem Schreiben, oder braucht es eine zweite Bestätigung; (Q2) für welche Verzeichnisse entstehen eigene Unterverzeichnis-`AGENTS.md`.
- **Entscheidung:** Q1 — Planung mit Zielstruktur, Klassifikationstabelle und `DELETE`-Liste **ist** der Prüf-Stopp; umgesetzt wird erst nach `freigabe: true`, ohne separaten zweiten Bestätigungsschritt. Q2 — Scope-Dateien nur für `definitions/app/` und `tools/`; `definitions/`, `docs/` und `wissen/` erhalten keine eigenen Scope-Dateien, tiefe Workflows wandern nach `docs/agents/` mit einzeiligem Trigger-Verweis aus der Root-Datei.
- **Begründung:** Jede zusätzliche Bestätigungsschleife kostet eine Runde ohne Erkenntnisgewinn; die Projektleitung hat die Planung ohnehin freizugeben. Für den Scope gilt: eigene Dateien nur dort, wo eigenständige, nicht in der Root wiederholte Regeln existieren — das sind real `definitions/app/` (SPA) und `tools/` (Werkzeuge/Tests); ein Root-`app/` existiert nur im verteilten Zielprojekt.
- **Auswirkung:** `wissen/aufgaben/a59-agents-md-refactoring.md` (Q1/Q2 beantwortet, `aktuell` auf planner-Inventur), Auftrag an den `planner`: Inventur + Klassifikationstabelle + Zielstruktur, keine Umsetzung. `AGENTS.md`/`definitions/AGENTS.md` bleiben bis zur Freigabe unverändert.

## 2026-12-14: A58 P12/P13 – Dry-Run-Bericht vorgelegt, Bestandsarchivierung bleibt an den Wellenabschluss gebunden

- **Aufgabe:** [A58: Log-Archivierung](/aufgaben/a58-log-archivierung.md)
- **Kontext:** P1–P11 sind umgesetzt und lokal committet (P7 `ea01129`, Doku `6ff7d6c`), die Projektleitung hat den Rest von A58 freigegeben. Offen waren der Erstlauf auf den echten Logs (AK-9) und der Abschluss (Spiegel, Doku).
- **Entscheidung:** Stichtagsvorschlag für den Erstlauf ist `2026-11-30` (letzter Tag des Vormonats, Standard-Stichtag des Trockenlaufs). Danach: Projekt-Log 3 von 5 Einträgen (83.725 B) nach `wissen/archiv/log-2026-11.md`, Entscheidungslog 53 von 78 (53.084 B) nach `wissen/entscheidungen/archiv/log-2026-11.md`; kein Split (beide unter 250 KiB), Zählprobe 5→5 bzw. 78→78, keine Fortsetzungsdateien. Der Bericht wird vorgelegt, die Ausführung bleibt an seine Sichtung und den bestätigten Wellenabschluss gebunden.
- **Begründung:** AK-9 verbietet den Erstlauf ohne Sichtung/Freigabe; der Vormonatsletzte hält den laufenden Dezember aktiv, hält beide Archive unter 300 KiB und entspricht dem dokumentierten Vorschau-Stichtag.
- **Auswirkung:** `wissen/aufgaben/a58-log-archivierung.md` enthält den Bericht mit Zahlen; die echten Logs sind unverändert. Spiegel `definitions/tools/` → `tools/` byte-identisch (T7 grün), Feature-Doku nachgezogen. Kein Push; Root-Suite und `definitions/verify.sh` laufen zentral durch den Master.

## 2026-12-13: App darf Status „Offen“ setzen (R1 erweitert)

**Entscheidung:** Die App darf zusätzlich zu `Klarung` und `Geschlossen` den Status `Offen` setzen. Bei Aufgaben werden dabei `task_status: offen` und `phase: 2 Planung` geschrieben; `owner` und `freigabe` bleiben unverändert. Bei Elementen ohne `task_status` (z. B. Wellen) wird `status: Offen` gesetzt.

**Begründung:** Die Projektleitung muss Aufgaben nach nachgetragenen Informationen oder einer nicht möglichen Abnahme wieder an den Agenten zurückgeben können. Bisher war nur der Weg in die Klärung möglich, nicht zurück. `owner` bleibt bewusst separat umschaltbar; `phase` geht auf Planung zurück, damit keine offene Aufgabe in einer späten Phase hängt.

**Auswirkung:** R1 in `wissen/projekt/planung.md` ist um `Offen` erweitert; `meta.py`, die Detailansicht und die zugehörigen Tests sind über A53 angepasst. Die Pausiert-Semantik beim Klick auf `Offen` ist in der A53-P3-Entscheidung dokumentiert.

## 2026-12-13: A51 wartet auf A50-Merge; Planung/Doku laufen vorab

**Entscheidung:** A51 (Datei-Locks) bleibt in Welle 3 freigegeben, die Umsetzung startet aber erst nach dem Merge von A50. Vorab werden der Planabgleich mit dem aktuellen Code-Stand und die Dokumentation auf der Feature-Seite erledigt.

**Begründung:** A51-P4 (Commit-Barriere) hängt an A50-P1 (API-Durchsetzung); A50 und A51 ändern dieselben heißen Dateien (`session.py`, `server.py`, `README.md`). Parallele Umsetzung würde Merge-Konflikte und doppelte Arbeit erzeugen.

**Auswirkung:** A51 bleibt bis zum A50-Merge in `geplant`; eine Sitzung bereitet Plan und Doku vor, die Umsetzung folgt nach dem Merge.

## 2026-12-13: A54 Master-Worker-Protokoll beschlossen

**Entscheidung:** Master-Sessions dürfen Worker-Sessions nativ anstoßen (`opencode run --session <ID> -p …`) und hängende Worker unterbrechen. Die Statusfrist beträgt 10 Minuten (Parameter, bei Bedarf anpassbar), die automatische Kanalprüfung läuft alle 10 Minuten. Subagenten bleiben im `unter_agenten`-Baum ihres Workers. Das wird als eigene Aufgabe A54 geplant, nicht in A50 integriert.

**Begründung:** Regeln allein garantieren keinen Kanal-Check: Das Datei-Postfach wird von einem Worker mitten im Lauf nicht gelesen. Push, Automation und eine Master-Wache sichern die Zusammenarbeit; das Postfach bleibt der auditierbare Kanal. Die Projektleitung hat diese Eckpunkte am 2026-12-13 bestätigt.

**Auswirkung:** Neue Aufgabe A54 in Welle 3; A50-Abschnitt „Session-Koordination" wird um die Master-Worker-Pflichten erweitert statt doppelt angelegt. Umsetzung erst nach Freigabe der Projektleitung.

## 2026-12-13: Session-Namen kommen aus der Registry

**Entscheidung:** Der Anzeigename einer Session wird als optionales Feld `name` in der Registry gespeichert (`wissen/sessions/s<id>.json`). Die Sessions-Tabelle zeigt Name und ID; fehlt der Name, gilt die ID. Die App liest dafür nicht die OpenCode-Session-Datenbank.

**Begründung:** Die Tabelle zeigte nur technische IDs, wodurch keine Zuordnung möglich war. Die Registry ist der stabile, dokumentierte Datenweg der App; ein Zugriff auf OpenCode-Interna würde die App an die Session-Datenbank koppeln.

**Auswirkung:** Neue Aufgabe A55; `session.py` erhält `--name`/`name`, die API liefert das Feld, der Sessions-Reiter zeigt es. Bestehende Einträge ohne Namen bleiben gültig.

## 2026-12-13: A56 Tagesstart – App-URL, Logs, Session-Bereinigung, Telegram

**Entscheidung:** Die App-URL liegt zentral als `app_url` in `/content/config.json` (außerhalb des Repos, gitignored). Der Tagesstart wird ein Skript plus verbindliche Regel. Das Session-Log wird bei jedem Start rotiert (Archiv unter `wissen/sessions/logs/<datum>.md`) und das aktuelle Log geleert. Registry-Einträge bekommen `gestartet`; beim Start werden tote/beendete Sessions entfernt, lebende untätige nur markiert, nach einem Container-Neustart (neue Boot-ID) gelten alte Einträge als tot. Telegram bekommt nur Meldungen mit Handlungsbedarf, einzeln pro Session, mit direktem Datei-Link; Routine-Digests entfallen.

**Begründung:** Die lokale Adresse funktioniert nicht (Colab-Tunnel, wechselnde Domain), daher muss die URL nach dem Hochfahren zentral gesetzt werden. Getrennte, rotierte Logs verhindern, dass über den Tag Müll mitgeschleppt wird. Da der Container selten länger als 5 Stunden läuft, ist eine Altersgrenze über Boot-ID und Startdatum verlässlicher als Heartbeat allein. Einzelne handlungsorientierte Nachrichten sind für die Projektleitung wertvoller als laufende Sammelberichte; die Kontrolle bleibt beim Master.

**Auswirkung:** Neue Aufgabe A56 (Welle 3). Abhängig von A54 (Berichtskette/Wache) und A55 (Session-Namen). Die Projektleitung übergibt nach jedem Hochfahren die aktuelle Tunnel-URL.

## 2026-12-13: Fragen-Kanal – Fragen gehören in die Aufgabe

**Entscheidung:** Worker stellen offene Fragen in ihre Aufgaben-Datei (Abschnitt `# Fragen an die Projektleitung`, nummeriert) und arbeiten parallel an allem weiter, was nicht von der Antwort abhängt. Sie melden dem Master: Fragen offen, Anzahl, Aufgabenlink. Der Master schickt der Projektleitung eine Telegram-Nachricht mit Projekt, Session, Kurzfassung und direktem App-Link auf die Aufgabe. Antworten kommen direkt unter die Frage oder als Mensch-Nachtrag.

**Begründung:** Die Aufgabe ist der gemeinsame Kommunikationskanal; Fragen gehen dort nicht verloren und sind im richtigen Kontext beantwortbar. Worker müssen nicht untätig warten, und die Projektleitung bekommt genau eine handlungsorientierte Nachricht mit Link statt vieler unklarer Zwischenmeldungen.

**Auswirkung:** Neue Aufgabe A57 (Welle 3), abhängig von A54 (Protokoll/Wache) und A56 (App-URL/Link-Bau/Telegram-Format).

## 2026-12-13: Abschluss-Meldung – Session-Fenster schließen

**Entscheidung:** Sobald eine Worker-Session fertig ist (Status `fertig`/`beendet`, Aufgabe abgeschlossen und Sperre freigegeben), schickt der Master der Projektleitung eine Telegram-Nachricht mit Session, Ergebnis und dem Hinweis, das Fenster zu schließen. Solange noch Arbeit läuft, kommt keine solche Meldung.

**Begründung:** Die Projektleitung soll offene Session-Fenster erst schließen, wenn die Arbeit wirklich abgeschlossen ist – und nicht selbst raten müssen, wann eine Session fertig ist.

**Auswirkung:** A56 ergänzt das Telegram-Format um die Abschluss-Meldung, A54 den Status `fertig`; die 5-Minuten-Kontrolle des Masters prüft es laufend.

## 2026-12-13: A57 Fragen-Kanal – Antwort-Zuordnung und Verarbeitungs-Quittung

**Entscheidung:** Antworten werden auf zwei Wegen zugeordnet: direkt unter der Frage als `> **Antwort (Mensch, YYYY-MM-DD):** …` oder als Mensch-Nachtrag der App mit `Q<N>`-Bezug im Text (`> **Nachtrag (Mensch, …):** zu Q2: …`). Ein Nachtrag ohne Q-Bezug ist eine allgemeine Information und beantwortet keine Frage. Nach der Umsetzung quittiert der Worker mit `> **Verarbeitet (Worker, YYYY-MM-DD):** …`; die Wache meldet beantwortete, aber unquittierte Fragen als `frage_unverarbeitet`.

**Begründung:** Der Mensch-Nachtrag landet immer am Dateiende – ohne Bezug wäre nicht eindeutig, welche Frage gemeint ist. Die Verarbeitungs-Quittung macht „Antwort liegt vor, Worker hat sie noch nicht umgesetzt" maschinell erkennbar (AK-6) und bleibt eine reine Markdown-Konvention ohne neue Abhängigkeiten.

**Auswirkung:** `definitions/tools/fragen.py` parst beide Antwortwege; `session.py frage melden` meldet offene Fragen und pflegt `aufgabe`/`offene_fragen` in der Registry; die Wache (`session_master_worker.py`) meldet `frage_unmeldet`/`frage_unverarbeitet`. Die Regel steht byte-identisch in beiden `AGENTS.md`.

## 2026-12-13: A57 P4 – Wiederholungsschutz für Fragen-Telegram

**Entscheidung:** Die zuletzt gesendete Fragen-Meldung wird in einer Zustandsdatei neben der Telegram-Config gehalten (`.fragen_meldungen.json` im `--config`-Verzeichnis). Schlüssel ist die Aufgabe (normalisierter `--datei`-Pfad, sonst `session:<session>` bzw. `global`), verglichen wird ein SHA-256-Hash über den fertigen Meldungstext; nur die letzte Meldung je Aufgabe zählt. Gleicher Text wird nicht erneut gesendet; `--wiederholen` ist der bewusste Bypass. Geschrieben wird erst nach erfolgreichem Versand, atomar.

**Begründung:** Laufzeitzustand gehört zur Telegram-Config und nicht ins OKF-Bundle – so bleibt das Wissens-Repository frei von Betriebsdaten, und Tests können den Zustand über `--config` in einem tmp-Verzeichnis isolieren.

## 2026-12-13: A54 Q1 – AGENTS-Abschnitte Session-Koordination und Master-Worker-Koordination zusammenführen

**Entscheidung:** Option (b) aus A54-Q1: Die beiden Abschnitte „Session-Koordination" und „Master-Worker-Koordination" werden zu einem einzigen Abschnitt zusammengeführt (Projektleitung, 2026-12-13, über den Master in der Aufgabe beantwortet).

**Begründung:** Ein zusammengeführter Abschnitt vermeidet doppelte oder unklare Regelblöcke für dieselben Pflichten; der A50-Test muss dafür angepasst werden statt ihn als Grund für zwei Abschnitte zu behalten.

**Auswirkung:** P7 in A54 führt die Abschnitte in beiden `AGENTS.md` zusammen, passt den A50-Test `test_agents_regel_session.py` (`t5d`, Titel/Position) entsprechend an und richtet T9a/T9c auf den zusammengeführten Abschnitt aus. Umsetzung erst nach Master-Freigabe (Zentral-Lauf). Q2 (P5-T7d) bleibt bei der Default-Annahme (umsetzen), bis die Projektleitung anders antwortet.

## 2026-12-13: Zentral-Lauf – Fixture-Fix via A54 vor Push, kein Ausnahme-Push (Option 1a)

- **Aufgabe:** [A54: Master-Worker-Protokoll](/aufgaben/a54-master-worker-protokoll.md)
- **Kontext:** Der eine zentrale Lauf über A56+A57 (Root-Suite + `verify.sh`) endete mit Exit 1 auf beiden Ebenen: 6 failed / 2190 passed, alle 6 in der vorbestehenden Verify-Fixture-Kette (`test_verteilung` t3/t4/t10, `test_setup_verteilung` t5b/t13, `test_neues_projekt`-Fixture) — keine A56-/A57-eigenen Rotstellen. Die Projektleitung stand vor der Wahl Fixture-Fix zuerst oder dokumentierte Ausnahme-Push.
- **Entscheidung:** Option 1a (Projektleitung, 2026-12-13, via Fragen-Session an den Master): Fixture-Fix durchführen, **kein** Ausnahme-Push. Der Master hebt das A54-Tabu ausschließlich für diesen Fix auf, danach läuft **ein** neuer zentraler Lauf (Root-Suite + `verify.sh`); Push (u. a. A57 lokal `101bdcc`+`5060b23`) erst nach diesem Lauf und Master-Freigabe.
- **Begründung:** Die volle Kette ist das vereinbarte Push-Tor; ein Ausnahme-Push würde bekannte rote Fixture-Tests in `main` fortschreiben. Der Fix ist klein und abgegrenzt (Fixture-Kopien/Importkette von `telegram_send.py` → `tagesstart`).
- **Auswirkung:** A54-Session erhält einen begrenzten Erstauftrag nur für die 6 Fixture-Fehler (fokussiert getestet inkl. Spiegel, kein Push durch A54). Alle übrigen A54-Pakete bleiben bis zum neuen Zentral-Lauf tabu. Ergebnis (Fix-Umfang, Lauf-Ergebnis) meldet der Master der Projektleitung.

## 2026-12-13: A58 Gate B – PL-Freigabe erteilt (Chat-Freigabe), Gate A bleibt

- **Aufgabe:** [A58: Log-Archivierung](/aufgaben/a58-log-archivierung.md)
- **Kontext:** Die TDD-Feinplanung P1–P13 (Klarstellungen 1–5 eingearbeitet) lag vor (`task_status: geplant`), `freigabe` stand auf `false` (Gate B).
- **Entscheidung:** Die Projektleitung hat A58 ausdrücklich freigegeben (Chat-Freigabe über die Fragen-Session an den Master, 2026-12-13); der Master setzt `freigabe: true` in der Aufgabendatei. Mitbestätigt sind die Defaults: Session-Log-Vortagsarchivierung bleibt (kein Löschen ohne Archiv) und das Entscheidungslog-Schema mit den Pflichtfeldern Aufgabe/Kontext/Entscheidung/Begründung/Auswirkung. Umsetzung und Coder-Beauftragung erst nach Gate A (gepushter A56-Stand nach Fixture-Fix via A54 + neuem Zentral-Lauf).
- **Begründung:** Gate B ist das Menschen-Recht für die Freigabe; die Defaults vermeiden eine Änderung der A56-Rotation und sichern die Log-Schema-Verbindlichkeit aus den Klarstellungen.
- **Auswirkung:** `wissen/aufgaben/a58-log-archivierung.md` trägt `freigabe: true` mit Chat-Protokollvermerk in den Ergebnissen; zuständige Session ist die A56-Session (gleiche Datei `tagesstart.py`, seriell). Bis Gate A keine Umsetzung, kein Push.

## 2026-12-12: Halter-PID statt CLI-PID für Sessions; Selbstschutz beim Aufräumen

**Entscheidung:** Die Session-Registry speichert als `pid`/`prozess_start`/`boot_id` die Identität des **Halter-Prozesses**, nicht die des kurzlebigen `session.py`-CLI-Prozesses. `halter_pid()` läuft die Ahnenkette hoch, solange der direkte Ahne eine Shell ist (bash, sh, dash, zsh, ksh, fish, …), und nimmt den ersten Nicht-Shell-Ahnen (typisch `opencode-pty`, pro Session langlebig); endet die Kette vorher, gilt der letzte Nicht-init-Ahne. `SESSION_HALTER_PID` (positive PID eines existierenden Prozesses) überschreibt. `aufraeumen(eigene_id=…)` entfernt nie den eigenen Eintrag – die aufrufende Session lebt per Definition. `start`, `claim`, `release` und `heartbeat` frischen außerdem den eigenen Heartbeat auf.

**Begründung:** Der S9-Test der Testphase zeigte: `start` speicherte die PID des CLI-Prozesses, der sofort danach endet. Der nächste `claim` hielt die eigene Session für tot, entfernte ihren Registry-Eintrag und endete mit Exit 2 („Eintrag ohne id"), während die Aufgaben-Sperre liegen blieb. Der Halter-Ahne lebt so lange wie die Session; Selbstschutz und Heartbeat decken die Restfälle ab.

**Auswirkung:** `definitions/tools/session.py` (`halter_pid`, `_halter_identitaet`, Selbstschutz-Verdrahtung) und `definitions/tools/session_abgleich.py` (`eigene_id`); Tests in `test_session.py`, `test_claim.py` (S9-Regression) und `test_session_abgleich.py`. Bestehende Tests, die die CLI-PID-Semantik festschrieben, wurden angepasst (Halter im Fixture injiziert; die Belegt-Meldung altert den Heartbeat bewusst). Details: [A46](/aufgaben/a46-session-abgleich.md).

## 2026-12-12: A47 in Worktree-Isolation gestartet; Reaper-Lücke als Folgeauftrag

**Entscheidung:** A47 (Aufgaben-Claim) wird in einem eigenen Git-Worktree (`a47-claim`) auf Basis eines Snapshots von A45-P3/A46-P2/P3 umgesetzt, während eine parallele OpenCode-Session im Hauptbaum an A45/A46/A52 arbeitet. Der Merge in den Hauptbaum erfolgt, sobald die parallele Session ihren Stand committed hat. Aus dem A47-Review: Die A46-Aufräumfunktion `_sperrdateien_der_session` wird auf das A47-Sperrformat (`wissen/aufgaben/.sperren/<aufgabe>.lock`) umgestellt – verankert in [A50](/aufgaben/a50-sperr-durchsetzung.md).

**Begründung:** Beide Sessions würden sonst dieselben Dateien (`session.py`, Tests, `.gitignore`) gleichzeitig bearbeiten – genau der Schaden, den A47 verhindern soll, obwohl die Sperrmechanik noch nicht existiert. Die Entscheidung zur Worktree-Isolation traf die Projektleitung.

**Auswirkung:** A47 hängt nicht mehr am Fortschritt der parallelen Session; der Hauptbaum bleibt unverändert. Bis zur Reaper-Umstellung (A50) blockiert eine tote A47-Sperre höchstens bis zum TTL-Ablauf, dann übernimmt der nächste Claim sie nach Lebendigkeitsprüfung.

## 2026-12-12: Agenten-Modelle temporär auf SubQ Savant 1.4 Free zurückgestellt

**Entscheidung:** Auf Anweisung der Projektleitung laufen **alle Agenten** vorübergehend wieder auf `opencode/subq-savant-1.4-free` (Hauptagent und Subagenten). Umgesetzt in `opencode.jsonc`/`definitions/opencode.jsonc` (`model`), in `definitions/agents/*.md` (Quelle) und `.opencode/agents/*.md` (installiert); Modell-Doku (`definitions/README.md`, `docs/startprompt.md`, `docs/uebergabeprotokoll.md`) nachgezogen.

**Begründung:** Ausdrückliche Weisung der Projektleitung; die Umstellung ist als **temporär** gedacht („temporär"). Sie folgt auf die zuvor angeordnete DeepSeek-Zuordnung und ersetzt sie, bis die Projektleitung erneut wechselt.

**Auswirkung:** Neue Sessions und Subagenten-Aufträge laufen auf SubQ Savant 1.4 Free. Revidierbar: Ein weiterer Wechsel erfolgt nur per Weisung der Projektleitung.

## 2026-12-12: Agenten-Modelle auf DeepSeek V4.1 Flash Free umgestellt

**Entscheidung:** Auf Anweisung der Projektleitung laufen **alle Agenten** wieder auf `opencode/deepseek-v4.1-flash-free`: der Hauptagent/Projektmanager und die Subagenten planner, coder, reviewer, tester, documenter. Umgesetzt in `opencode.jsonc` (`model`) und je Agent-Datei im Frontmatter (`definitions/agents/*.md` als Quelle, `.opencode/agents/*.md` als installierte Kopie); Modell-Doku (`definitions/README.md`, `docs/`) nachgezogen.

**Begründung:** Ausdrückliche Weisung der Projektleitung. Ein einheitliches Modell für alle Rollen bleibt bestehen; `deepseek-v4.1-flash-free` ist über den OpenCode-Provider verfügbar (kostenlos) und war bereits zuvor das Subagenten-Modell.

**Auswirkung:** Löst die Zuordnung auf `opencode/subq-savant-1.4-free` ab. Neue Sessions und neue Subagenten-Aufträge laufen auf DeepSeek V4.1 Flash Free. Revidierbar bei abweichender Weisung.

## 2026-12-12: A44 Graphify-Code-Navigation (Technik E1–E8)

**Entscheidung:** Die Code-Navigation im PM-Tool nutzt Graphify als lokalen, deterministischen Code-Knowledge-Graph (tree-sitter-AST, keine LLM-Credits für Code) und wird so eingebunden: **E1** Der Skill liegt als Snapshot unter `definitions/skills/graphify/` und wird über `setup.sh` (Abschnitt 4c) verteilt; kein `graphify install` im Ziel, kein OpenCode-Plugin (Hook-Verhalten ist versionsabhängig). **E2** `graphify-out/` wird gitignored (generiert, projektlokal; 7,6 MB im Repo, `graph.json` wird bei jedem Build neu geschrieben). **E3** Aktualisierung über `tools/graphify_setup.sh --update` in `start.sh` und nach Code-Änderungen statt Git-Hooks. **E4** Deterministischer Build nur bei fehlendem `graphify-out/graph.json`, immer `--code-only` mit `GRAPHIFY_BACKEND=none`, Timeout 300, best effort. **E5** CLI-Fund über `GRAPHIFY_BIN` → PATH → `~/.local/bin` → uv-/pipx-Pfade; Installation `uv tool install graphifyy`, Fallback `pipx install graphifyy`. **E6** Test-Isolation über `GRAPHIFY_SKIP`/`PYTEST_CURRENT_TEST` und Fake-CLI. **E7** Kein Versions-Pin; ausschließlich das offizielle Paket `graphifyy`. **E8** Mehrdeutige Symbole werden mit `FILE:NAME` präzisiert.

**Begründung:** Der Installer-Lauf im Ziel würde `AGENTS.md` verändern (Drift zu `definitions/AGENTS.md`) und eine zweite fremdsprachige Regelquelle anlegen (E1); der Graph ist eine Ableitung und erzeugt sonst hohen Diff-Lärm (E2); Git-Hooks hätten Nebenwirkungen auf jedes `commit`/`checkout` (E3); Backend-Autodetection und API-Keys sind im Container unnötig (E4); `uv tool install` legt die Binaries außerhalb des PATH ab (E5); echte Builds in Tests wären langsam und nicht idempotent (E6); das Repo führt `definitions/tools/` und den Spiegel `tools/`, wodurch Symbole doppelt vorkommen (E8).

**Auswirkung:** Graphify erschließt den Programmiercode, QMD bleibt für `wissen/` zuständig, `rg` ist der Fallback ohne Graph/CLI. Neue Dateien: `definitions/tools/graphify_setup.sh`, `definitions/skills/graphify/**`, Tests in `definitions/tools/tests/` und `definitions/app/tests/`. Details: [A44](/aufgaben/a44-graphify-code-navigation.md).

## 2026-12-12: W3-Planung abgeschlossen (A45–A51), Umsetzung startet mit A45; A51 zuletzt

**Entscheidung:** Der `planner` hat A45–A51 in **33 TDD-Pakete** zergliedert (Abschnitt „Welle 3: Session-Kommunikation & Koordination" in [Planung](/projekt/planung.md)), inklusive Modulaufteilung `session.py` / `session_abgleich.py` / `session_sperren.py` / `session_postfach.py` / `pruefe_sperren.py` als Voraussetzung echter Parallelität. Die Umsetzung startet mit **A45-P1** (Fundament, blockiert alle anderen Pakete). **A51** (Datei-Locks/Commit-Hook, Ausbaustufe, `priority: niedrig`) wird **zuletzt eingeplant**; die endgültige Entscheidung fällt nach der Abnahme von A45–A50.

**Begründung:** Empfehlung des `planner`: A51 setzt A45–A50 voraus, und ein hängender Commit-Hook könnte alle Sessions blockieren. Aufgaben- und Wellen-Gate sind für alle sieben Aufgaben offen (`freigabe: true`), die Planung ist damit abgeschlossen. Revidierbar: Die Projektleitung kann A51 jederzeit vorziehen.

**Auswirkung:** A45–A50 sind `geplant` und können beauftragt werden; A51 bleibt `geplant`, aber ohne Beauftragung in dieser Runde. Alle sieben Aufgaben stehen auf `phase: 4 Umsetzung`; Plan und Status sind committed und gepusht.

## 2026-12-12: Session-Kommunikation & Koordination mehrerer Sessions (Konzept) + Aufgaben A45–A51 in Welle 3

**Entscheidung:** Für bis zu **zehn parallele Arbeitssessions im selben Colab-Container/Rechner-Verzeichnis** baut das PM-Tool eine dateibasierte Koordination (Konzept mit der Projektleitung abgestimmt): (1) gemeinsame Registry `wissen/sessions/` mit Identität, Heartbeat und Unter-Agenten als Kinder der Arbeitssession, Historie im getrackten `log.md`; (2) Lebendigkeit über **PID + Prozess-Startzeit + Container-Boot-ID**, Heartbeat nur als weiches Signal – Start-Abgleich, Abgleich vor jedem Claim und periodisch, damit keine Sperre einer nicht mehr existierenden Session stehen bleibt; (3) Aufgaben-Sperren per `O_EXCL` mit Lease, Datei-Überschneidungsprüfung und **Halter = Arbeitssession** (Unter-Agenten werden verliehen, nie Halter); (4) Postfach und strukturierte Übergabe zwischen Sessions; (5) App-Reiter „Sessions" mit **Lösch-Markierung als Menschen-Kanal** (bei noch lebender Session Warnung + Bestätigung); (6) gestufte Durchsetzung: verbindliche Regeln + API-Prüfung, harte Barriere erst in der Ausbaustufe. Die sieben Aufgaben **A45–A51** sind in **Welle 3** angelegt (`freigabe` ausstehend, Menschen-Recht); Planung durch den `planner` folgt.

**Begründung:** Ausdrückliche Vorgaben der Projektleitung (2026-12-12): bis zu 10 Sessions im selben Container; nach jedem Start muss der reale Session-Bestand ermittelt werden; das System darf Dateien auf keinen Fall gesperrt halten, wenn die Sessions nicht mehr existieren; aktuelle Sessions müssen im PM-System in einem eigenen Reiter sichtbar sein und löschbar markiert werden können; die Sperre muss auch für Unter-Agenten abgedeckt sein. Gleiches Dateisystem erlaubt echte atomare Datei-Sperren (`O_EXCL`) statt verteilter Protokolle.

**Auswirkung:** Neue Aufgaben A45–A51 (Welle 3) und Feature [Session-Kommunikation & Koordination](/features/session-kommunikation.md). Laufzeitdateien (Registry, Sperren, Postfach) sind JSON/Lock und gitignored, damit der OKF-Bundle-Scan unverändert bleibt; `wissen/sessions/log.md` ist getrackt. Die bekannte R8-Grenze (kein Locking im MVP) wird damit für parallele Sessions geschlossen. Revidierbar, insbesondere ob A51 (Datei-Locks/harte Durchsetzung) umgesetzt wird.

## 2026-12-12: Agenten-Modelle auf SubQ Savant 1.4 Free umgestellt

**Entscheidung:** Auf Anweisung der Projektleitung laufen **alle Agenten** auf `opencode/subq-savant-1.4-free`: der Hauptagent/Projektmanager und die Subagenten planner, coder, reviewer, tester, documenter. Umgesetzt in `opencode.jsonc` (`model`) und je Agent-Datei im Frontmatter (`definitions/agents/*.md` als Quelle, `.opencode/agents/*.md` als installierte Kopie).

**Begründung:** Ausdrückliche Weisung der Projektleitung; ein einheitliches Modell für alle Rollen vereinfacht die Zuordnung. Das Modell ist über den OpenCode-Provider verfügbar (Status beta, Preis 0).

**Auswirkung:** Neue Sessions und neue Subagenten-Aufträge nutzen SubQ Savant 1.4 Free. Die bisherige Zuordnung (PM `mimo-v2.6-pro`, Subagenten `deepseek-v4.1-flash`) ist damit abgelöst. Revidierbar bei abweichender Weisung. **Abgelöst** durch die neuere Entscheidung „Agenten-Modelle auf DeepSeek V4.1 Flash Free umgestellt" (oben).

## 2026-12-12: QMD-Wissenssuche integriert (Skill + Setup + Arbeitsweise)

**Entscheidung:** Das PM-Tool nutzt für die Wissensdatenbank künftig **QMD** (`tobi/qmd`) als lokale Suchschicht. `definitions/setup.sh` installiert QMD best effort (npm/bun global oder projektlokal unter `.qmd/`), legt die Sammlung `wissen` mit Kontexten für Aufgaben, Features, Entscheidungen, Projekt und Wellen an und baut den Index. Der Wrapper `tools/qmd_wissen.py` kapselt Suche, Trefferabruf und Indexpflege; der Skill `qmd-wissenssuche` beschreibt den Ablauf. In `AGENTS.md` ist verankert: erst suchen, dann nur die Treffer lesen; nach Änderungen an `wissen/` den Index auffrischen. Ohne QMD bleibt `rg -n` der Fallback.

**Begründung:** Spezifische Fragen sollen nicht mehr das Lesen aller Markdown-Dateien erfordern. QMD kombiniert BM25, Vektorsuche und Reranking lokal; der Skill macht die Nutzung für Projektmanager und Subagenten verbindlich. Die Installation bleibt optional, damit Setup in Umgebungen ohne Node >= 22 oder Netz nicht bricht.

**Auswirkung:** Neue Dateien: `definitions/tools/qmd_wissen.py`, `definitions/tools/qmd_setup.sh`, `definitions/tools/tests/test_qmd_wissen.py`, `definitions/skills/qmd-wissenssuche/SKILL.md`. `setup.sh` verteilt Werkzeug und Skill projektlokal (`.opencode/skills/`) und richtet QMD in Abschnitt 11 ein; `verify.sh` meldet den QMD-Status als Hinweis (kein Pflicht-Gate). `.qmd/` ist gitignored; der Index ist eine Ableitung, Datenquelle bleibt `wissen/`.

