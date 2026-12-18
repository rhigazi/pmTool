# OKF Projekt-Manager (SPA)

Browserbasierte Oberfläche für **eine Person**, die ein OKF-Projekt in Mensch-KI-Zusammenarbeit führt: Status, Zuständigkeit (`owner`), Nachträge und Wellen auf einen Blick — direkt über dem OKF-Bundle `wissen/` als **einziger Datenquelle**.

Die App ist ein **Tracker**. Die eigentliche Projektarbeit läuft im OpenCode-CLI-Chat: der Projektmanager-Agent steuert `planner`, `coder`, `reviewer`, `tester` und `documenter`; die Oberfläche macht den Stand sichtbar und erlaubt die menschlichen Eingriffe (Nachtrag, „Klarung", „Geschlossen", „Offen", owner umschalten).

- **Status (2026-12-15):** **Alle Aufgaben inklusive A39 sind abgeschlossen** (inkl. Welle 3: Session-Kommunikation mit A45–A52/A54–A58, A51/A53/A56/A58/A60 sowie A61 Tagesplan-Diagramm). A39 wurde von der Projektleitung ohne gemeinsame Runde geschlossen — der Test erfolgt beim nächsten neu angelegten Projekt; bei Befunden wird A39 über den „Offen"-Knopf (A53) wieder geöffnet. **Letzter vollständiger Root-Lauf (Lauf 4, 2026-12-14 auf `f4b4183`): 2590 passed, 0 failed**, `verify.sh` Exit 0, `main`-Push `c5b4fcc`; aktueller Testbestand nach A61: **1984 App-Tests + 608 Werkzeug-Tests = 2592 gesammelt** (kein neuer Volllauf nötig — neue Arbeitsweise: Aufgabe einzeln abschließen und je Aufgabe pushen). Hinweise: [Testrunde A39](docs/a39-testrunde.md) und [Lückenliste](docs/lueckenliste-a39.md) bleiben als Referenz; Abnahme-Restvermerk **A21-Fenster-Smoke** (Display nötig); bewusst offene K-Klammern (A36-K5, A38-K3, A38-K6).
- **Projektstand & Historie:** [docs/uebergabeprotokoll.md](docs/uebergabeprotokoll.md), [wissen/log.md](wissen/log.md)
- **Projektwissen:** [wissen/index.md](wissen/index.md)

---

## Schnellstart — Colab

Der einfachste Weg ist das mitgelieferte Notebook **[PMTool.ipynb](PMTool.ipynb)** (Badge „Open in Colab" in der ersten Zelle). Es installiert OpenCode-CLI, klont das Repo und startet die App.

Manuell in einer Colab-Sitzung:

```bash
!git clone https://github.com/rhigazi/pmTool
```

```python
%run /content/pmTool/definitions/app/start_colab.py   # Umgebung + App starten (neuer Browser-Tab)
```

Alternativ relativ — dann `%cd` in einer eigenen Zeile davor:

```python
%cd /content/pmTool
%run definitions/app/start_colab.py
```

Ohne `%cd` schlägt der relative Pfad fehl (`File not found`), weil das
Notebook-Verzeichnis in einer frischen Sitzung `/content` ist.

Der Start **muss** als Kernel-Aufruf (`%run`) erfolgen: Colabs Port-Freigabe
wirkt nur im Notebook-Kernel. Ein `!`-Befehl läuft als Unterprozess ohne
Kernel-Kanal — dann bleibt nur die unbrauchbare Adresse `127.0.0.1:5000` stehen
(das Skript nennt dann den Ausweg).

Die App öffnet sich in einem **neuen Browser-Tab** über den sicheren,
authentifizierten Colab-Link (`google.colab.kernel.proxyPort`). Fallback ist
`serve_kernel_port_as_window` (Nutzer-Snippet, in Colab als veraltet markiert),
Notbehelf die Anzeige in der Zelle (`serve_kernel_port_as_iframe`).

Schritt-für-Schritt-Anleitung inkl. Colab-Secrets und Telegram-Zelle: **[docs/colab-start.md](docs/colab-start.md)**.

### Test-Instanz / Abnahme-Instanz

Für die Abnahme den echten Nutzerpfad testen — **frischer Clone von GitHub**
(nie den Dev-Ordner kopieren) in einer frischen Colab-Runtime, getrennt von der
Entwicklungs-Instanz:

```python
!git clone https://github.com/rhigazi/pmTool /content/pmTool-test
```

```python
%cd /content/pmTool-test
%run /content/pmTool-test/definitions/app/start_colab.py
```

Das Bundle wird aus dem Skriptpfad abgeleitet (`<Klon>/wissen`), ein gesetztes
`BUNDLE_ROOT` hätte Vorrang — der Klon-Name ist also egal.

Smoke-Check: Liste (Status/`owner`) → Detail (Markdown, Status-Knöpfe `Klarung`/`Geschlossen`/`Offen`)
→ Nachtrag einfügen → Formular Aufgabe/Welle → Entscheidungen/Projekt.
Aktualisieren: `!cd /content/pmTool-test && git pull`, dann Startzeile erneut.

## Schnellstart — lokal

Voraussetzungen: Python 3 mit `flask`, `pyyaml`, `pytest` (fehlende Pakete installiert `start.sh` bei Bedarf). Optional für Browser-Tests: `moli` (Installation: `bash definitions/setup.sh --global`).

```bash
bash start.sh                  # Server auf http://localhost:5000
```

Der Server lauscht nur lokal. Nützliche Optionen:

| Aufruf | Wirkung |
|---|---|
| `bash start.sh` | lokal starten (`BUNDLE_ROOT=$PROJEKT/wissen`, Port 5000) |
| `bash start.sh --desktop` | Desktop-Fenster (pywebview, **optional**) auf `http://127.0.0.1:5000` — siehe „Desktop-Modus (optional)" |
| `bash start.sh --colab` | startet nur den Server ohne Port-Freigabe (Unterprozess); in Colab stattdessen `%run /content/pmTool/definitions/app/start_colab.py` in einer Code-Zelle |
| `bash start.sh --neu` | Reset von `wissen/` auf die leere Vorlage (mit Backup), dann Start — siehe „Neues Projekt beginnen" |
| `bash start.sh --dry-run` | Trockenlauf: zeigt nur, was getan würde (installiert/löscht/startet nichts; `verify.sh` wird dabei still übersprungen) |
| `bash start.sh --skip-verify` | ohne Setup-Prüfung |
| `bash start.sh --help` | Hilfe |

Beenden mit **Strg+C** (kein Traceback). `start.sh` ist ein Werkzeug der Repo-Wurzel und wird nicht in Zielprojekte verteilt.

### Desktop-Modus (optional)

Die App kann statt im Browser als eigenes Fenster laufen. Der Desktop-Modus ist ein **zusätzlicher** Startweg: Der Prozess hostet dieselbe Flask-App im eigenen Prozess und lädt dieselbe Oberfläche über Loopback (`http://127.0.0.1:5000`) — kein zweites Frontend, keine LAN-Freigabe.

```bash
bash start.sh --desktop          # Fenster auf http://127.0.0.1:5000
PORT=5001 bash start.sh --desktop  # wenn 5000 schon belegt ist
```

Voraussetzung ist das **optionale** Paket `pywebview` (wird bewusst nicht automatisch installiert und ist nicht Teil der Pflicht-Pakete in `start.sh`):

```bash
python3 -m pip install pywebview
```

- **Fehlt pywebview**, bricht nur der Desktop-Start mit einer deutschen Meldung und Exit 1 ab; der normale Server-/Browser-Betrieb funktioniert unverändert.
- **Linux:** pip-pywebview allein genügt oft nicht — zusätzlich wird ein Fenster-Backend (GTK/WebKit, z. B. `python3-gi`/`gir1.2-webkit2-4.1`) benötigt. Die Meldung weist auf diesen Abschnitt hin.
- **`BUNDLE_ROOT`:** gleiche Semantik wie im Browser-Betrieb — die Umgebungsvariable hat Vorrang, sonst `<Projekt>/wissen`. Das Bundle wird nur lesend verwendet.
- **Port:** `PORT` aus der Umgebung, Default 5000; ist er belegt, bricht der Start mit einem Hinweis auf `PORT=<frei>` ab. `--desktop` ist mit `--neu`, `--dry-run` und `--skip-verify` kombinierbar, aber **nicht** mit `--colab` (die Modi schließen sich aus).
- **Nicht der Colab-Weg:** In Colab gibt es kein Fenster-Backend; dort bleibt `%run /content/pmTool/definitions/app/start_colab.py` der Start (siehe [docs/colab-start.md](docs/colab-start.md)).

Direkt ohne `start.sh` (z. B. in einem per `setup.sh` verteilten Projekt): `python3 app/desktop.py`.

---

## Funktionen der Oberfläche

- **Listenansicht (Übersicht):** Tabelle aller **Aufgaben** (`type: Task`, A64) mit Status, `owner`, „zuletzt geändert", **Welle** (A31) und Arbeitsstatus-Zeile (A30: `aktuell` der Subagenten); Filter nach den 6 UI-Status und nach `owner` (alle/mensch/ai/ohne), Filter nach Welle (A27); **Suchfeld** (A25, mehrere Wörter = UND, umlaut-/ß-tolerant, kombinierbar mit den Filtern). „Klarung"-Zeilen sind hervorgehoben; Aufgaben ohne zugewiesene Kennung tragen die Marke **„neu"** (A28) mit Kennungs-Hinweis und Freigabe-Knopf (Menschen-Kanal `POST /api/freigabe`). **Nur Aufgaben (A64):** Wellen, Tagesplan, Technische Spec, User Stories, Features, Projekt-Dateien und Dateien ohne Titel (Session-Logs) erscheinen nicht mehr in der Übersicht; „Zuletzt geändert" und „Offene Rückfragen (Klarung)" führen ebenfalls nur Aufgaben. Die Filterung passiert in der UI (`liste.js`, `nurAufgaben`); `GET /api/overview` liefert weiterhin alle Einträge, und die Wellen-Metadaten für Wellen-Filter und Spalte „Welle" stammen unverändert aus dieser Antwort (kein Zusatz-Request). Die Ansichten „Wellen"/„Aufgaben" sowie `/api/aufgaben`/`/api/wellen` bleiben unverändert.
- **Mehrfachauswahl + Statuswechsel in der Übersicht (A62):** Aufgabenzeilen der Hauptübersicht haben eine Checkbox; auswahlfähig sind nur Aufgaben (`typ: Task`) ohne `schreibgeschuetzt: true` — schreibgeschützte Aufgaben (Archiv/reservierte Dateien) erhalten keine Auswahl. Andere Eintragstypen erscheinen seit A64 gar nicht mehr in der Übersicht; die A63-Erweiterung auf alle Einträge wurde zurückgenommen (Meldungen wieder „Aufgabe/Aufgaben" bzw. „Keine Aufgabe geändert."). Bei mindestens einer Auswahl erscheint oberhalb der Tabelle die Aktionsleiste „N ausgewählt“ mit den Statusknöpfen `Klarung`, `Geschlossen`, `Offen` und „Auswahl aufheben“; ohne Auswahl ist sie verborgen. Ein Statusklick sendet je ausgewählter Aufgabe sequenziell `POST /api/meta` mit `{ path, status }` (Menschen-Kanal, kein `freigabe`, kein Batch-Endpunkt) und lädt die Übersicht unter Erhalt von Filtern, Suche und Wellenauswahl neu. Bei vollständigem Erfolg wird die Auswahl geleert und eine grüne Meldung nennt die Anzahl (z. B. „2 Aufgaben auf „Geschlossen“ gesetzt.“); bei Teil-/Fehlern bleibt die Liste stehen, eine rote Meldung trennt „Geändert (n)“ und „Nicht geändert (n)“ mit Aufgabentiteln (keine Dateipfade) und nur die fehlgeschlagenen Aufgaben bleiben ausgewählt. Schreibschutz (403), Datei-Sperren (409) und ungültige Ziele (400) setzt weiterhin der Server durch; während der Anfragen sind Knöpfe und Checkboxen gesperrt.
- **Detailansicht:** Frontmatter-Kopf und gerendertes Markdown (eigener, XSS-sicherer Minimal-Renderer), Formular „Nachtrag einfügen", owner-Umschalter, ausschließlich die Status-Buttons `Klarung`, `Geschlossen` und `Offen` (A53: `Offen` setzt bei Aufgaben `task_status: offen` und `phase: 2 Planung`, bei Wellen `status: Offen`; `owner` und `freigabe` bleiben unverändert); Status und owner kommen aus den serverseitig abgeleiteten Feldern `ui_status`/`hinweis`/`owner_default` (A35) — **einzige Mapping-Quelle ist `status.py`, einen JS-Spiegel gibt es nicht mehr**; **Wellen-Zuordnung** per Dropdown (A27) und **Sperrgrund-Anzeige**, solange Aufgabe oder zugeordnete Welle nicht freigegeben sind (A29).
- **Schreibschutz-Signal (A36/A58):** Reservierte KI-Dateien (`index.md`, `log.md`, `features.md`) und alle Archivdateien unter `archiv/` (nie Schreibziel; Archiv-Aufgaben mit `type: Task` bleiben in der Übersicht sichtbar) tragen serverseitig `schreibgeschuetzt: true`; die Detailansicht blendet dann alle Schreibaktionen aus und zeigt den Hinweis „Schreibgeschützt — diese Datei pflegen Projektmanager und documenter (KI)." Seit A62 liefern auch die Listeneinträge (`/api/overview`, `/api/aufgaben`, `/api/wellen`) das Feld `schreibgeschuetzt`; schreibgeschützte Einträge erhalten in der Übersicht keine Mehrfachauswahl. Die reservierte Namensliste kennt die UI nicht; der Server-403 bleibt als zweite Barriere.
- **Unter-Aufgaben (A34):** Knopf „Unter-Aufgabe anlegen" in der Detailansicht einer Aufgabe (Inline-Formular, Kennung `A{xxx}.{uuu}` vergibt die App, `welle` wird geerbt); Abschnitt „Unter-Aufgaben (n)" mit Tabelle, Tiefe genau eine Ebene.
- **Wellen:** Freigabe-Marke „freigegeben/nicht freigegeben" in der Wellen-Liste (A29), Freigabe-Knopf im Wellen-Detail (Menschen-Kanal), Ansicht „Aufgaben dieser Welle (n)".
- **Formulare:** neue **Aufgabe** oder **Welle** anlegen — mit Erfolgsanzeige und kopierbarem Kurzkontext für die Übergabe an die KI (Wellen-Linktext zeigt den Wellen-Titel).
- **Feature-Liste (A23):** Menüpunkt „Feature List" zeigt alle Features mit Status; Klick öffnet die zugehörigen Aufgaben (offen/in Bearbeitung/erledigt).
- **Tagesplan (A60/A61):** Die Übersicht zeigt oben den kompakten Tagesplan-Block (Nächster Schritt, Parallel, Blockiert, Link auf die Datei) und ein **automatisch erzeugtes SVG-Abhängigkeitsdiagramm**: Knoten je Schritt mit Statusfarbe, Pfeile für `abhängig von`, gestrichelte Linien für `parallel mit`, nächster Schritt hervorgehoben. Pflege nur in `wissen/sessions/tagesplan.md` — Diagramm und Block folgen automatisch, keine separate Diagrammpflege.
- **Sessions & Koordination (A45–A52, A54–A58):** Reiter „Sessions" zeigt Registry, Sperren und Postfach; Aufgaben-Claim/Release, Datei-Sperren mit Commit-Barriere, Start-Abgleich toter Sessions, Tagesstart-Übersicht und Log-Archivierung.
- **Log-Archivierung (A58):** Projekt- und Entscheidungslog werden nach Wellenabschluss monatsweise archiviert; die App zeigt aktive Teile und Archivmonate (eingeklappt, schreibgeschützt).
- **Entscheidungen-/Projekt-Ansicht:** zeigt die Einträge aus `wissen/entscheidungen/log.md` sowie die Projekt-Unterpunkte (Konzept, Technische Spec, User Stories, Phasen, Log) — über den bestehenden Datei-Endpunkt, ohne zusätzliche API. Jeder Eintrag hat einen **Anker (A38)**: der Link öffnet den konkreten Eintrag (`#/detail/<pfad>#<anker>`), nicht den Seitenanfang; die Detailansicht scrollt dorthin.

**Statuswerte (UI):** `Klarung` · `Offen` · `In Arbeit` · `Testing` · `Dokumentation` · `Geschlossen`.
Sie sind eine Sicht auf das bestehende Workflow-Feld `task_status` (bzw. `status` bei Wellen) — es gibt kein zweites Statusmodell.
**Zuständigkeit:** `owner: mensch | ai` — `mensch` heißt „die Projektleitung ist dran" (z. B. Antwort auf eine Klärung, Abnahme), `ai` heißt „der Projektmanager/Agent ist dran".

## Datenhaltung

Alles liegt im OKF-Bundle **[wissen/](wissen/index.md)** — Markdown mit YAML-Frontmatter. Die App führt keine Zweitdatenbank.

- **Nachträge** der Projektleitung stehen als sichtbarer Block direkt in der jeweiligen Datei: `> **Nachtrag (Mensch, YYYY-MM-DD):** …`
- **Reservierte Dateien** wie `index.md`, `log.md`, `features.md` pflegt ausschließlich die KI (Projektmanager/`documenter`); die App lehnt Schreibzugriffe darauf mit **403** ab. Dasselbe gilt seit A58 für alles unterhalb eines `archiv`-Ordners: Archivdateien sind lesbar; in der Übersicht erscheinen davon seit A64 nur Archiv-Aufgaben (`type: Task`, schreibgeschützt), archivierte Logs nicht mehr. Jeder Schreibweg auf Archivdateien endet mit **403**. Schreibbar sind über die App: Nachtrag anfügen, Aufgabe/Welle anlegen, `owner` ändern sowie `task_status` auf `Klarung`, `Geschlossen` oder `Offen` setzen.
- Die Lese-API leitet `ui_status`, `hinweis` und `owner_default` serverseitig aus `status.py` ab (einzige Mapping-Quelle) und markiert reservierte Dateien top-level sowie in den Listeneinträgen mit `schreibgeschuetzt: true` (A35/A36/A62). Bei `true` blendet die Detailansicht alle Schreibaktionen aus und zeigt einen Hinweis, die Übersicht bietet für den Eintrag keine Mehrfachauswahl; der Server-403 bleibt als zweite Barriere bestehen.
- Schreibzugriffe erfolgen atomar; parallele Arbeitssessions koordinieren sich über Aufgaben- und Datei-Sperren (A47/A51), die die Schreib-API für Session-Aufrufer prüft (A50). Die App selbst bleibt der Menschen-Kanal ohne `X-Session-Id`.

## Entwicklung & Tests

```bash
python3 -m pytest definitions/app/tests -q   # App-Suite (Stand 2026-12-15: 1984 Tests gesammelt)
python3 -m pytest -q                        # Root-Suite = App-Suite + definitions/tools/tests (608 Tests gesammelt; letzter Volllauf 2026-12-14: 2590 passed, 0 failed)
bash definitions/verify.sh .                 # Umgebungs-Check → Exit 0 = vollständig
```

- **UI-Tests** laufen über HTTP gegen den laufenden Server plus den Node-DOM-Harness; optional mit echtem `moli` (Browser-Szenarien, Screenshots). Der DOM-Harness liegt zentral in `tests/dom_helfer.py` (A37) — die früheren Kopien in den UI-Testdateien sind abgelöst.
- **E2E und Desktop sind Teil der App-Suite:** `test_e2e.py` (E2E-Regression, A22) und `test_desktop.py` (Desktop-Modus, A21) laufen im selben `pytest definitions/app/tests`-Lauf mit — kein separater Aufruf nötig.
- **Testisolation:** Tests arbeiten ausschließlich auf Fixture-Kopien unter `tmp_path` bzw. `/tmp/opencode/…` — das echte Bundle `wissen/` wird nie beschrieben.
- **Aufgabenweise Tests statt Pflicht-Gesamtlauf:** Jede Aufgabe wird einzeln abgeschlossen: fokussierte TDD-Tests plus direkt betroffene Nachbartests (bei geteilten Werkzeugen/Fixtures wie `verify.sh`, `setup.sh`, `session.py`, `tagesstart.py`), Review, Doku, Commit und Push je Aufgabe. Der vollständige Root-Lauf (`pytest -q`) und `verify.sh` sind kein Pflicht-Gate pro Aufgabe und laufen nur auf Auftrag bzw. bei Bedarf (z. B. vor einer Abgabe).
- **Flaky-Zone:** Bei paralleler Tester-/Coder-Arbeit können App-Test-/verify-Läufe gelegentlich rot sein — serialisierte Läufe sind stabil (Empfehlung: Testläufe serialisieren).

## Neues Projekt einrichten

`definitions/` ist die Single Source of Truth für Regeln, Subagenten und die App. Mit `setup.sh` wird alles in ein Zielprojekt verteilt, `verify.sh` prüft die Installation:

```bash
bash definitions/setup.sh /pfad/zum/projekt          # Regeln, Subagenten, App verteilen
bash definitions/setup.sh --wissen /pfad/zum/projekt # zusätzlich OKF-Gerüst anlegen
bash definitions/verify.sh /pfad/zum/projekt         # Installation prüfen (Exit 0 = ok)
```

Optionen von `setup.sh`: `--wissen`, `--global` (Subagenten nach `~/.config/opencode/agents/`, Skills nach `~/.agents/skills/`, optional `moli`), `--force`. Vorhandene Dateien werden ohne `--force` nie überschrieben.

> **Hinweis:** `verify.sh` prüft das **vollständige** Projekt — inklusive OKF-Wissensgerüst (`wissen/index.md`, `features.md`, `log.md` u. a.). Ein Ziel **ohne** `--wissen` hat dieses Gerüst nicht und endet bei der Verify-Prüfung mit Exit 1. Für neue Projekte daher `setup.sh --wissen` nutzen (oder das Wissensgerüst separat anlegen).
>
> **Teilgerüst** (nur einige der 8 Pflichtdateien vorhanden, z. B. `wissen/index.md` da, `features.md` nicht): `verify.sh` (A40) meldet die fehlenden Dateien in einer eigenen Meldung. `setup.sh --wissen` allein hilft dann **nicht** — bei vorhandenem `wissen/index.md` wird der Wissens-Abschnitt übersprungen (die fehlende Datei bleibt fehlend), fehlt `index.md`, überschreibt die Vorlage die vorhandenen Wissensdateien. Die fehlenden Dateien in diesem Fall **einzeln** aus `definitions/wissen-vorlage/` ergänzen.

Die **mitverteilte Vorlagen-README** liegt in [definitions/README.md](definitions/README.md) — sie beschreibt die Installation in Zielprojekten und wird hier bewusst nicht dupliziert.

## Projektregeln & Scope-Dateien

Die Projektregeln liegen in drei Schichten (A59, `definitions/docs/agents/verteilung-und-spiegel.md`):

| Schicht | Datei | Inhalt |
|---|---|---|
| Root | [AGENTS.md](AGENTS.md) | repo-weite Fakten, Befehle, Git-/Sicherheitsregeln und Trigger-Verweise; **116 Zeilen** (Ziel ≤150). Quelle ist `definitions/AGENTS.md`, diese Datei ist ihr byte-identischer Spiegel |
| Scope | `app/AGENTS.md`, `tools/AGENTS.md` | nur die Regeln des jeweiligen Bereichs; im Dev-Repo ist `definitions/app/AGENTS.md` bzw. `definitions/tools/AGENTS.md` die Quelle, `tools/AGENTS.md` die committete Kopie (Drift-Test) |
| Details | `docs/agents/*.md` | die tiefen Workflows: `aufgaben-lebenszyklus.md`, `tagesstart-sessions.md`, `wissen-und-code-navigation.md`, `okf-pflege.md`, `verteilung-und-spiegel.md` |

- Die Root-Datei bleibt schlank und nimmt keine Bereichsregeln auf; ein neuer Workflow gehört nach `docs/agents/<thema>.md`, in der Root bleibt ein einzeiliger Trigger: „Bei …: lies zuerst `docs/agents/<datei>.md`."
- **Verteilung:** `setup.sh` Abschnitt `1b` kopiert `definitions/docs/agents/*.md` einzeln nach `<ziel>/docs/agents/` (Bestandsschutz wie bei `AGENTS.md` — ohne `--force` wird nichts überschrieben); die Scope-Dateien reisen mit `definitions/app/` (Abschnitt 10) bzw. `definitions/tools/` (Abschnitt 4) mit.
- **Prüfung:** `verify.sh` meldet ein fehlendes `docs/agents/*.md` als **Warnung** (Exit bleibt 0), weil ältere Zielprojekte das Verzeichnis noch nicht haben; die Struktur selbst sichern Tests (`test_agents_struktur.py`, `test_verteilung.py`).

## Neues Projekt beginnen

Ein frischer Klon bringt das Projektwissen des Vorbilds mit. `start.sh` erkennt das an pmTool-spezifischen Markerdateien (`wissen/aufgaben/a1-okf-bundle.md`, `wissen/features/okf-projekt-manager-spa.md`) und bietet beim Start den Reset auf die leere Vorlage an:

```bash
bash start.sh                  # fragt bei vorbefülltem wissen/: „Neues leeres Projekt beginnen? [j/N]"
bash start.sh --neu            # Reset ohne Rückfrage (Backup + Vorlage), dann Start
bash start.sh --neu --dry-run  # zeigt nur den Plan — ändert nichts
```

- **Ja** = Reset wie `tools/neues_projekt.py --ja` (erst Backup, dann Vorlage), danach Start mit leerem Projekt.
- **Nein / Strg+D** = unveränderter Normalstart, es wird nichts gelöscht.
- **Kein TTY** (Pipe, Skript, Hintergrund) = nur Hinweistext, kein Reset (fail-safe).
- **Laufender Server** auf dem Port = Hinweis vor der Rückfrage, kein Reset (kein zweiter Start).
- Der Reset wirkt immer auf `<Projekt>/wissen` (das Werkzeug ignoriert `BUNDLE_ROOT`); weicht `BUNDLE_ROOT` ab, nennt der Hinweis ausdrücklich das Reset-Ziel.
- `--neu` funktioniert auch, wenn `wissen/` fehlt (wird aus der Vorlage angelegt, ohne Backup); ohne `--neu` bleibt ein fehlendes `wissen/` ein Abbruch.
- `--neu` ist mit `--colab` kombinierbar. In Colab bleibt der Kernel-Aufruf von `start_colab.py` der Startweg; den Reset dort wie unten beschrieben ausführen (siehe [docs/colab-start.md](docs/colab-start.md)).

Der Reset läuft ausschließlich über `tools/neues_projekt.py` (eine Lösch-Implementierung, Backup-Pflicht); schlägt er fehl, bricht der Start ab. Die manuelle Variante bleibt:

```bash
python3 tools/neues_projekt.py        # 1. Plan: Löschziel, Backup-Pfad, Vorlage — ändert nichts
python3 tools/neues_projekt.py --ja   # 2. ausführen: erst Backup, dann Reset
bash definitions/verify.sh .          # 3. Umgebungs-Check → Exit 0 = vollständig
bash start.sh                         # 4. App startet mit leerem Projekt
```

Danach enthält `wissen/` exakt die Vorlage (`index.md`, `features.md`, `log.md`, `aufgaben/`, `entscheidungen/`, `projekt/`) — die App zeigt keine Aufgaben und keine Wellen; das Projekt wird über die App bzw. den Projektmanager neu angelegt. In Colab ist Schritt 4 stattdessen `%run /content/pmTool/definitions/app/start_colab.py`.

> **Achtung:** `--ja` löscht das **gesamte Projekt-Wissen** in `wissen/`, inklusive versteckter Dateien, Nachträgen und Entscheidungen. Vorher entsteht automatisch ein Backup `wissen-backup-YYYYMMDD-HHMMSS.tar.gz` im Repo-Root; schlägt das Backup fehl, wird **nichts** gelöscht. Das Backup ist danach die einzige Kopie dieses Wissens — sichern oder an einen sicheren Ort verschieben.

Details: Ohne `--ja` wird ausschließlich der Plan ausgegeben (Exit 0, Dateisystem unverändert). `--backup PFAD` legt das Backup-Ziel fest, muss aber innerhalb des Repo-Roots liegen. Fehlt oder unvollständig ist die Vorlage, bricht das Skript ab und nennt die fehlende Datei — ohne zu löschen. Ein zweiter Lauf direkt nach einem Reset ist idempotent (neues Backup, gleiches Ergebnis).

Das Werkzeug liegt in der Quelle `definitions/tools/neues_projekt.py`; `setup.sh` verteilt es samt Tests nach `tools/` und legt im Zielprojekt zusätzlich `definitions/wissen-vorlage/` sowie `definitions/verify.sh` an (die Vorlage braucht das Werkzeug, verify.sh verweist der Erfolgstext). Im Entwicklungs-Repo ist `tools/` nur die installierte Kopie — Änderungen immer in `definitions/tools/` vornehmen.

**Auffrischen im Dev-Repo:** Im Repo-Root liegt die Quelle bereits unter `definitions/`. Ein Lauf `bash definitions/setup.sh . --force` aktualisiert dort nur die vorhandenen Spiegel (`AGENTS.md`, `.opencode/agents/`, `opencode.jsonc`, `tools/`) und kopiert **nichts auf sich selbst**: `definitions/verify.sh`, `definitions/wissen-vorlage/` (Abschnitt 4b), `wissen/` (5, nur im `--wissen`-Lauf) und `app/` (10) werden übersprungen („übersprungen (Quelle = Ziel)"). So entsteht kein zweites `app/` neben `definitions/app/`, und `wissen/` bleibt unangetastet (der Plain-Lauf ohne `--wissen` führt Abschnitt 5 gar nicht aus). Einzige Ausnahme: Wer `setup.sh` direkt auf `definitions/` richtet, legt dort die Projektspiegel an — für die Auffrischung ist immer das Repo-Root das Ziel. Die Root-Suite (`pytest -q`) testet deshalb nur `definitions/tools/tests/` und ignoriert den Spiegel `tools/tests/` (`conftest.py`); eine Drift-Prüfung wacht darüber, dass beide Bäume inhaltsgleich bleiben.

## Wissenssuche (QMD, optional)

QMD ist eine lokale Suchmaschine über das Bundle `wissen/` ([tobi/qmd](https://github.com/tobi/qmd)): BM25-Volltext, semantische Vektorsuche und lokales Reranking — ohne Cloud. Die KI sucht damit gezielt und liest nur die Treffer, statt alle Markdown-Dateien durchzugehen — weniger Token, präzisere Treffer. Ohne QMD bleibt alles nutzbar; dann gilt der `rg`-Fallback. Die Arbeitsregel „erst suchen, dann gezielt lesen“ ist im Skill [.opencode/skills/qmd-wissenssuche/SKILL.md](.opencode/skills/qmd-wissenssuche/SKILL.md) und in [AGENTS.md](AGENTS.md) verankert.

**Einrichtung:** `definitions/setup.sh` richtet QMD automatisch ein (best effort, braucht Node >= 22 und npm/bun; `--no-qmd` bzw. `QMD_SKIP=1` überspringt es, `QMD_SKIP_EMBED=1` nur die Embeddings). Es legt die Sammlung `wissen` samt Kontexten an und baut den Index. Manuell bzw. zum Nachholen:

```bash
bash tools/qmd_setup.sh .        # QMD installieren (falls nötig) + Projektindex aufbauen
```

**Nutzung** über den Wrapper (kapselt die QMD-CLI, findet das Projekt über `wissen/index.md`):

```bash
python3 tools/qmd_wissen.py suche "Wellen Freigabe" -n 8           # exakte Begriffe (BM25)
python3 tools/qmd_wissen.py frage $'intent: ...\nlex: ...\nvec: ...'  # Konzepte, hybrid + Reranking
python3 tools/qmd_wissen.py hole "#docid:zeile:anzahl"             # Treffer gezielt lesen
python3 tools/qmd_wissen.py mehr "aufgaben/a3*.md"                 # mehrere Dokumente per Glob
python3 tools/qmd_wissen.py status                                 # Index-Status
python3 tools/qmd_wissen.py info                                   # Projekt-/QMD-Pfade
```

**Index pflegen** nach Änderungen an `wissen/`:

```bash
python3 tools/qmd_wissen.py update          # schnell: nur Volltextindex
python3 tools/qmd_wissen.py aktualisieren   # inkl. Embeddings (Vektorsuche)
```

Vor jeder Suche wird der Index automatisch aufgefrischt, wenn sich `wissen/` geändert hat (`--kein-update` bzw. `QMD_AUTO_UPDATE=0` schaltet das ab; ein Update-Fehler blockiert die Suche nicht); `update`/`aktualisieren` bleiben für manuelle Läufe und Embeddings.

- Der Index liegt **gitignored** unter `.qmd/`; er wird pro Projekt neu aufgebaut. `.qmd/index.yml` wird generiert und nicht manuell gepflegt. Das erste `embed` lädt lokale Modelle (ca. 2 GB); `suche` funktioniert auch ohne Embeddings, `frage` wird erst damit semantisch. Ohne GPU laufen Embedding und Reranking auf der CPU und können spürbar dauern — `suche` bleibt der schnelle Einstieg.
- Fehlt QMD (kein Node >= 22, kein Netz), Suche per `rg -n "<begriff>" wissen/`; ein erneuter Lauf von `tools/qmd_setup.sh` holt QMD nach. Exit 2 des Wrappers heißt „QMD nicht installiert“.
- Setup-Skript: [tools/qmd_setup.sh](tools/qmd_setup.sh); Details zur Nutzung im Skill [.opencode/skills/qmd-wissenssuche/SKILL.md](.opencode/skills/qmd-wissenssuche/SKILL.md).

## Code-Navigation (Graphify, optional)

Graphify ist eine lokale, deterministische Code-Navigation ([Graphify](https://github.com/Graphify-Labs/graphify), tree-sitter-AST, keine LLM-Credits für Code): Aus dem Programmiercode entsteht ein Knowledge-Graph, den die KI gezielt abfragt (`query`, `path`, `explain`, `def`, `callers`, `importers`, `outline`) statt Dateien breit zu durchsuchen. **Abgrenzung:** Graphify = Programmiercode · QMD = `wissen/` · `rg` = Fallback, wenn Graph oder CLI fehlen. Die verbindliche Regel steht in [AGENTS.md](AGENTS.md), der Skill liegt unter [.opencode/skills/graphify/SKILL.md](.opencode/skills/graphify/SKILL.md).

**Einrichtung:** `definitions/setup.sh` installiert die CLI best effort (`uv tool install graphifyy`, Fallback `pipx install graphifyy`) und baut den Graphen in Abschnitt „12) Code-Graph (Graphify)" — nur wenn er fehlt. Nur das offizielle Paket `graphifyy` (doppeltes y) verwenden. `--no-graphify` bzw. `GRAPHIFY_SKIP=1` überspringt den Build. Manuell bzw. zum Nachholen:

```bash
bash tools/graphify_setup.sh .              # CLI finden/installieren; Graph nur bauen, wenn er fehlt
bash tools/graphify_setup.sh . --update     # inkrementell aktualisieren (AST-only, ~5 s)
bash tools/graphify_setup.sh . --force      # vollständiger Neuaufbau
```

Gebaut wird mit `GRAPHIFY_BACKEND=none graphify extract . --code-only` (kein API-Key, kein Netz, Timeout). Der Graph liegt **gitignored** unter `graphify-out/` (nicht versioniert; `graph.json` allein ~3 MB) und wird beim Setup/Start neu aufgebaut; `start.sh` (Schritt 6b) hält ihn mit `graphify update .` aktuell.

**Nutzung** (Voraussetzung: `graphify-out/graph.json` existiert):

```bash
graphify query "Wie kommt eine Aufgabe in die App?"   # Teilgraph + file:line
graphify def _laeuft                                   # Definition mit file:line
graphify def tools/tests/test_verteilung.py:_laeuft    # FILE:NAME bei Mehrdeutigkeit
graphify outline tools/qmd_setup.sh                    # Symbole einer Datei
```

- Fehlt die CLI (kein `uv`/`pipx`, kein Netz) oder der Graph, bleibt alles nutzbar: Suche per `rg -n "<begriff>"`; ein erneuter Lauf von `tools/graphify_setup.sh` holt beides nach.
- `bash definitions/verify.sh .` meldet in Abschnitt „9) Code-Graph (Graphify, optional)" nur `✓`/`!` — ein fehlender Graph macht das Setup nicht rot.

## Telegram-Benachrichtigung

Der Projektmanager kann Statusmeldungen und Rückfragen per Telegram senden:

```bash
python3 tools/telegram_send.py --config config.json "Nachricht"
```

Für Meldungen mit Handlungsbedarf gibt es das knappe Meldeformat mit direktem Datei-Link (die App-URL kommt aus `config.json`):

```bash
python3 tools/telegram_send.py --session A54 --problem "…" --stand "…" \
  --aktion "…" --datei aufgaben/a54-master-worker-protokoll.md
# [pmTool][A54] Problem: … | Stand: … | Was du tun sollst: … | Datei: <app_url>/#/detail/…
```

Zum Abschluss einer Session:

```bash
python3 tools/telegram_send.py --fertig --session A56 --ergebnis "P1–P8 umgesetzt" \
  --datei aufgaben/a56-tagesstart.md
# [pmTool][A56] Fertig: P1–P8 umgesetzt | Fenster schliessen | Datei: <app_url>/#/detail/…
```

Ohne Problem und Aktion (bzw. ohne `--fertig`) wird nichts gesendet. `config.json` (Schlüssel `bot_token`, `chat_id`, `app_url`) ist **gitignored** und wird nicht mitgeklont. Secrets nie committen — in Colab werden sie über die Secrets-Zelle aus [docs/colab-start.md](docs/colab-start.md) erzeugt.

## Fragen-Kanal

Offene Fragen gehören in die Aufgabe statt in Wartezeit: Abschnitt `# Fragen an die Projektleitung` mit `Q1`, `Q2`, … (Kontext, Entscheidung, was bis zur Antwort weitergeht, Default-Annahme). Der Worker meldet sie dem Master:

```bash
python3 tools/session.py frage melden --aufgabe a57-fragen-kanal
```

Die Meldung (`art: frage`) trägt Aufgabe, Fragennummern, Anzahl und Detail-Link; `session.py status` zeigt „wartet auf Antwort". Antworten der Projektleitung stehen direkt unter der Frage (`> **Antwort (Mensch, …):**`) oder als Mensch-Nachtrag mit `Q<N>`-Bezug; nach der Umsetzung quittiert der Worker mit `> **Verarbeitet (Worker, …):**`. Die Wache (`session.py wache`) meldet unmeldete Fragen und unverarbeitete Antworten.

## Tagesstart

`python3 tools/tagesstart.py` wertet beim Tagesstart Logs und Session-Registry aus, rotiert das Session-Log, bereinigt die Session-Liste, gibt Startprompts aus und zeigt die Übersicht. Die App-URL wird zentral gesetzt:

```bash
python3 tools/tagesstart.py --url https://…
```

### Die drei Logs

Der Tagesstart hält drei Logs klein (A58):

- **Session-Log** `wissen/sessions/log.md`: wird bei jedem Tagesstart nach `wissen/sessions/logs/<datum>.md` archiviert und mit Standardkopf neu angelegt (höchstens ein Tag aktiv); `--keine-rotation` überspringt das.
- **Wissens-Logs** `wissen/log.md` und `wissen/entscheidungen/log.md`: Vorwarnung in der Übersicht ab **250 KiB** je Datei, mechanischer Split ab **300 KiB** in aktive Teile `log-2.md`, `log-3.md` … Der Split ist **kein** Archivieren — alle Teile bleiben aktiv und werden weiter gelesen.
- **Archivieren** ist ein eigener, seltener Schritt: Monatsarchive `archiv/log-<YYYY-MM>.md` (`-2.md` … bei Bedarf) entstehen nur mit Stichtag, nur durch den Master und erst nach bestätigtem Wellenabschluss.

```bash
python3 tools/tagesstart.py                              # Split + Trockenlauf-Bericht (nichts wird geschrieben)
python3 tools/tagesstart.py --rotieren-bis 2026-11-30    # Einträge bis 30.11. ins Monatsarchiv
python3 tools/tagesstart.py --kein-index                 # ohne QMD-Index-Update
```

Ohne `--rotieren-bis` bleibt es beim Trockenlauf-Bericht: Er nennt im Konjunktiv („Einträge würden migriert") nur abgeschlossene Monate — Vorschau-Stichtag ist der **letzte Tag des Vormonats** — und kennzeichnet die Zieldateien als „(geplant)"; geschrieben wird nichts. Mit `--rotieren-bis <YYYY-MM-DD>` wird scharf archiviert; ein ungültiges Datum endet mit Exit 2, Schreib- oder Entfernfehler mit Exit 1.

Wurde tatsächlich eine Logdatei geschrieben, frischt der Tagesstart den QMD-Index einmal je Lauf auf (`qmd_wissen.py update`, best effort, Timeout 60 s); `--kein-index` schaltet das ab. Scheitert das Update, steht im Bericht „Index nicht aktualisiert – Master muss nachholen".

Wissens-Logs werden nie vollständig gelesen: Die Suche läuft über QMD (`suche`/`frage`, dann `hole`/`mehr`), und `python3 tools/qmd_wissen.py hole <dokument> --eintrag <anker>` liefert genau einen Abschnitt. Die App zeigt aktive Teile normal und je Archivmonat eine eingeklappte Gruppe.

## Tagesplan

Der Master führt den Tagesablauf in einer rolling Datei `wissen/sessions/tagesplan.md` (Tagesschnitte `## YYYY-MM-DD`, neuester oben). Der Plan verweist nur auf Aufgabe plus Paket statt Details zu kopieren; die fachlichen Pakete und Testfälle stehen in der verlinkten Aufgabe [A60](/wissen/aufgaben/a60-tagesplan-master.md).

```bash
python3 tools/tagesplan.py pruefen              # Plan validieren (Exit 0/1)
python3 tools/tagesplan.py naechster            # nächsten offenen Schritt liefern
python3 tools/tagesplan.py pruefen --json       # JSON-Schema v1 für App/Tagesstart
python3 tools/tagesplan.py naechster --tag 2026-12-14 --json
```

`--tag` wählt einen Tagesschnitt (Default: neuester, `max(tage)`); `--bundle` setzt das OKF-Bundle. Exit 2 bedeutet Aufruffehler (ungültiger/unbekannter Tag oder kein Bundle). `tagesstart.py --uebersicht` zeigt den Tagesplan-Kopf (Nächster, Parallel, Blockiert) und warnt bei fehlendem oder veraltetem Plan; `--prompts` nimmt den Plan in den Master-Startprompt auf. Die App zeigt in der Übersicht oben einen kompakten, lesenden Block „Tagesplan“ mit Link auf die Datei (kein neuer Reiter oder Endpunkt) und darunter das automatisch erzeugte SVG-Abhängigkeitsdiagramm (A61: Knoten = Schritte, Pfeile = `abhängig von`, gestrichelt = `parallel mit`, Statusfarben, nächster Schritt hervorgehoben). Änderungen erfolgen ausschließlich in der Tagesplan-Datei — Block und Diagramm folgen beim nächsten Laden automatisch.

## Master-Worker-Protokoll

Der Master steuert Worker-Sessions über das Datei-Postfach (dauerhaft, auditierbar) plus Push. Nachrichten tragen `id`, `art` (`auftrag`, `statusabfrage`, `antwort`, `status`, `frage`), `bezug`, optional `faellig` und `prioritaet`; alte Nachrichten ohne diese Felder bleiben lesbar. Die Wache erkennt hängende Worker und eskaliert bis zur Unterbrechung:

```bash
python3 tools/session.py push <session-id> --text "Bitte Status melden"   # positional an opencode run; Hintergrund, --warten wartet
python3 tools/session.py wache                     # Exit 6 bei Auffälligkeit (10-Minuten-Frist, Sperr-TTL)
python3 tools/session.py eskaliere <session-id> --stufe 1   # 1 Push, 2 Unterbrechung, 3 Telegram; bereits erreichte Stufen werden übersprungen
python3 tools/session.py automation einrichten     # Kanalprüfung alle 10 min (idempotent)
python3 tools/session.py automation wache          # Wache-Automation der Master-Session (idempotent)
```

`push` übergibt keinen `delivery`-Parameter; bei beschäftigter Session bleibt die Nachricht in der Inbox, bis der laufende Turn abgeschlossen ist, und wird danach zugestellt (kein Abbruch).

## Weiterführendes

- **[docs/prd.md](docs/prd.md)** — Produktanforderungen und Produktentscheidungen
- **[docs/uebergabeprotokoll.md](docs/uebergabeprotokoll.md)** — Gesamtstand, Aufgabenstatus, offene Punkte
- **[docs/a39-testrunde.md](docs/a39-testrunde.md)** — vorbereitete Prüfschritte S1–S16 für die gemeinsame Testrunde
- **[docs/lueckenliste-a39.md](docs/lueckenliste-a39.md)** — A39-Testrunde: Befunde, Lücken und Folgeaufgaben-Kandidaten
- **[docs/colab-start.md](docs/colab-start.md)** — neue Colab-Sitzung starten
- **[wissen/index.md](wissen/index.md)** — Einstieg ins Projektwissen (Session-Start-Regel)
- **[wissen/projekt/phasen.md](wissen/projekt/phasen.md)** — Workflow, Phasenmodell, Aufgabenformat
- **[AGENTS.md](AGENTS.md)** — Arbeitsregeln des Projektmanagers und der Subagenten
- **[wissen/features.md](wissen/features.md)** — Features und offene Punkte
