# OpenCode-Definitionen (Single Source of Truth)

Dieses Verzeichnis bündelt **alle** OpenCode-Definitionen des Projekts. Damit starten ein neuer Container oder ein neues Projekt nicht bei Null.

## Inhalt

| Pfad | Inhalt |
|---|---|
| `AGENTS.md` | Projektregeln & PM-Workflow (wird von OpenCode automatisch geladen) — Root-Schicht, byte-identischer Spiegel der Projekt-`AGENTS.md` |
| `app/AGENTS.md`, `tools/AGENTS.md` | Bereichsregeln (Scope-Schicht): App/Server bzw. Werkzeuge; reisen mit `app/` bzw. `tools/` ins Zielprojekt mit |
| `docs/agents/` | Detail-Dokumente der Regelstruktur (Aufgaben-Lebenszyklus, Tagesstart/Sessions, Wissen- & Code-Navigation, OKF-Pflege, Verteilung & Spiegel) — werden nach `<projekt>/docs/agents/` verteilt |
| `agents/` | Subagenten: `planner`, `coder`, `reviewer`, `tester`, `documenter` |
| `opencode.jsonc` | Projekt-Konfiguration: Hauptagenten-Modell `opencode-go/deepseek-v4.1-flash` |
| `wissen-vorlage/` | Gerüst der OKF-Wissensdatenbank (Index, Log, Features, Aufgaben, Phasen, …) |
| `skills/` | Skill-Snapshots: `okf-knowledge-base`, `duckdb-docs`, `qmd-wissenssuche`, `graphify` — werden projektlokal nach `.opencode/skills/` und mit `--global` nach `~/.agents/skills/` verteilt |
| `tools/` | Werkzeuge der Vorlage: `session.py` (Session-Registry), `tagesstart.py` (Tagesstart), `tagesplan.py` (Tagesplan), `telegram_send.py`, `neues_projekt.py`, `qmd_wissen.py` (QMD-Suche), `qmd_setup.sh` (QMD-Installation/Index), `graphify_setup.sh` (Code-Graph) + Tests — wird nach `<projekt>/tools/` verteilt (Quelle; `<projekt>/tools/` ist nur die Kopie) |
| `app/` | SPA-App: Flask-Server (`server.py`), Desktop-Start (`desktop.py`, optional mit pywebview), Fachmodule, `static/` und Tests — wird nach `<projekt>/app/` verteilt |
| `setup.sh` | Installiert alles in ein Projekt / einen Container (inkl. `tools/`, `app/`, `definitions/verify.sh`, `definitions/wissen-vorlage/` und pytest) |
| `verify.sh` | Setup-Test: prüft Vollständigkeit und Funktion (nach Container-Neustart ausführen) |

## Modellzuordnung

| Rolle | Modell | Wo definiert |
|---|---|---|
| Projektmanager (Hauptagent) | `opencode-go/deepseek-v4.1-flash` | `opencode.jsonc` (`model`) |
| Subagenten (planner, coder, reviewer, tester, documenter) | `opencode-go/deepseek-v4.1-flash` | `agents/*.md` (Frontmatter `model`) |

Die Subagenten erben das Modell der Session nicht mehr — die Zuordnung ist explizit. Varianten (z. B. `#high`) können bei Bedarf im jeweiligen Agent-Frontmatter ergänzt werden.

## Projektregeln & Scope-Dateien

Die Regeln sind dreischichtig aufgebaut (A59); Quelle aller Schichten ist dieses Verzeichnis:

| Schicht | Datei | Umfang | Verteilung |
|---|---|---|---|
| Root | `AGENTS.md` | repo-weite Fakten, Befehle, Git-/Sicherheitsregeln, Trigger-Verweise (116 Zeilen, Ziel ≤150) | Abschnitt 1 → `<ziel>/AGENTS.md` |
| Scope | `app/AGENTS.md`, `tools/AGENTS.md` | nur die Regeln des jeweiligen Bereichs, keine Wiederholung der Root-Regeln | mit `app/` (Abschnitt 10) bzw. `tools/` (Abschnitt 4) |
| Details | `docs/agents/*.md` | tiefe Workflows (Aufgaben-Lebenszyklus, Tagesstart/Sessions, Wissen- & Code-Navigation, OKF-Pflege, Verteilung & Spiegel) | Abschnitt `1b` → `<ziel>/docs/agents/` |

- **Änderungen immer in `definitions/`**, nie in der Kopie: `AGENTS.md` und `docs/agents/*.md` werden danach byte-identisch gespiegelt (`cp definitions/AGENTS.md AGENTS.md`, `cp -r definitions/docs/agents/. docs/agents/`); Drift fangen `test_agents_struktur.py` (T1/T2/T5) und `test_verteilung.py` (T7) ab.
- Die Root-Datei bleibt schlank; neuer Tiefen-Inhalt gehört nach `docs/agents/<thema>.md` mit einzeiligem Trigger-Verweis in der Root- bzw. Scope-Datei.
- `verify.sh` (Abschnitt 1) prüft die `docs/agents/*.md` nur als **Warnung** — Exit bleibt 0, damit ältere Zielprojekte ohne das Verzeichnis nicht rot werden.

## Verknüpfung im Projekt `/app`

`/app` nutzt Symlinks, damit es nur **eine** Quelle gibt:

```
/app/AGENTS.md          → definitions/AGENTS.md
/app/.opencode/agents/  → definitions/agents/
/app/wissen/            → eigene Wissensdatenbank des Projekts (aus wissen-vorlage/ entstanden)
```

Änderungen an Regeln oder Subagenten daher immer in `definitions/` vornehmen.

## Nutzung

### Neuer Container / Container-Neustart

Das Container-Setup (`container.sh`) ruft automatisch auf:

```sh
bash /app/definitions/setup.sh /app --global --wissen
```

Damit sind Regeln, Subagenten, Skills, Werkzeuge, die App und (falls fehlend) das Wissensdatenbank-Gerüst sofort vorhanden; `pytest` wird bei Bedarf nachinstalliert.

**Setup-Test nach dem Neustart** (ein Befehl prüft alles — Dateien, Subagenten, Laufzeit, Test-Suite, CLI, App):

```sh
bash /app/definitions/verify.sh /app
```

Exit 0 = Setup vollständig und funktionsfähig. Der Test kann auch gegen ein frisch installiertes Projekt laufen: `bash definitions/verify.sh <projekt>`.

Fehlt in einem verteilten Ziel das OKF-Wissensgerüst (`wissen/`), meldet `verify.sh` das gezielt und nennt `setup.sh --wissen` als Lösung; Exit 0 gibt es nur mit vollständigem Gerüst.

### Neues Projekt

```sh
bash /app/definitions/setup.sh /pfad/zum/neuen/projekt --wissen --global
```

- `--wissen` legt `wissen/` (OKF-Gerüst) an, falls nicht vorhanden.
- `--global` installiert die Subagenten global (`~/.config/opencode/agents/`) und die Skills nach `~/.agents/skills/` — dann stehen sie in **allen** Projekten zur Verfügung.
- Ohne `--force` bleiben vorhandene Dateien unangetastet (kein Überschreiben von Projektstand).

### Auffrischen im Entwicklungs-Repo

Im Dev-Repo (Ziel = Elternordner dieses Verzeichnisses) frischt `bash definitions/setup.sh . --force` nur die bereits vorhandenen Spiegel (`AGENTS.md`, `.opencode/agents/`, `opencode.jsonc`, `tools/`) auf. Abschnitte 4b/5/10 werden dort übersprungen und Selbstkopien als „übersprungen (Quelle = Ziel)" gemeldet — so entsteht kein zweites `app/` neben `definitions/app/` und `wissen/` bleibt unangetastet.

### Nach Prozess-Änderungen

Wurde z. B. `wissen/projekt/phasen.md` im Projekt weiterentwickelt, die Vorlage aktualisieren:

```sh
cp /app/wissen/projekt/phasen.md /app/definitions/wissen-vorlage/projekt/phasen.md
```

## Session-Registry (parallele Sessions)

`tools/session.py` verwaltet die gemeinsame Registry paralleler Arbeitssessions unter `wissen/sessions/` (JSON, kein OKF-Scan; Historie in `wissen/sessions/log.md`). Jede Session hat einen Eintrag `s<id>.json`; das optionale Feld `name` ist ihr Anzeigename. Ohne Namen (Altdaten) zeigen `status` und die App weiterhin nur die technische ID.

```sh
python3 tools/session.py start --rolle coder --name "A55 – Session-Namen"
python3 tools/session.py name <session-id> "Neuer Name"   # Name einer registrierten Session setzen
python3 tools/session.py status                           # Name (ID), Rolle, Verzeichnis, Heartbeat
```

### Sperren und Commit-Barriere (A51)

Neben der Aufgaben-Sperre (`claim`/`release`) gibt es **Datei-Sperren** für gemeinsam genutzte heiße Dateien; ein Aufgaben-Claim übernimmt die Pfade aus `# Betroffene Dateien` automatisch (alles oder nichts) und `release` gibt sie mit frei. Abgelaufene Sperren toter Sessions räumt der Abgleich beim Start und vor jedem Claim weg.

```sh
python3 tools/session.py datei claim definitions/app/static/js/liste.js   # Exit 4 = fremde Sperre
python3 tools/session.py datei release definitions/app/static/js/liste.js
python3 tools/session.py datei liste
```

`tools/pruefe_sperren.py` prüft die gestagten Dateien und blockt den Commit, wenn eine Datei einer **anderen** Session gehört (`git commit` → Exit 4 mit Halter und Aufgabe). Der `pre-commit`-Hook wird bei `setup.sh` nach `.git/hooks/pre-commit` installiert (ein fremder Hook bleibt unangetastet). Notfall-Ausnahme nur über den Menschen-Kanal und mit Vermerk im Session-Log:

```sh
PMTOOL_SPERREN_FORCE="Projektleitung: Notfall" git commit -m "…"
```

## Master-Worker-Protokoll (Wache, Push, Eskalation)

Der Master steuert Worker-Sessions über das Datei-Postfach (dauerhaft, auditierbar) plus Push. Nachrichten tragen `id`, `art` (`auftrag`, `statusabfrage`, `antwort`, `status`, `frage`), `bezug`, optional `faellig` und `prioritaet`; alte Nachrichten ohne diese Felder bleiben lesbar.

```sh
python3 tools/session.py push <session-id> --text "Bitte Status melden"  # opencode run --session <ID> "<Text>" (Hintergrund; --warten wartet)
python3 tools/session.py arbeitsstatus --status arbeitet|wartet|blockiert|fertig --taetigkeit "…"
python3 tools/session.py wache                       # Auffälligkeiten (Exit 6): Heartbeat/Nachricht/Statusabfrage älter als 10 min, Sperre über TTL
python3 tools/session.py wache --frist 300           # Frist überschreiben
python3 tools/session.py eskaliere <session-id> --stufe 1   # 1 = Push, 2 = Unterbrechung (session.interrupt), 3 = Telegram; bereits erreichte Stufen werden übersprungen
python3 tools/session.py automation einrichten       # Kanalprüfung alle 10 Minuten (idempotent); ende pausiert sie
python3 tools/session.py automation wache            # Wache-Automation der Master-Session (idempotent)
```

`push` übergibt positional an `opencode run --session <ID> "<Text>"` – einen `delivery`-Parameter gibt es dort nicht. Bei beschäftigter Session bleibt die Nachricht in der Inbox, bis der laufende Turn abgeschlossen ist, und wird danach zugestellt; der laufende Turn wird nicht abgebrochen. Die API-Operation `session.prompt` kennt dafür `delivery: queue` (nach Turn-Ende) bzw. `steer` (vor dem nächsten Modellaufruf, Default). Eskalationsstufen werden im Session-Log protokolliert; Stufe 3 ohne Telegram-Konfiguration bleibt ein Hinweis in der Ausgabe.

## Fragen-Kanal

Offene Fragen gehören in die Aufgabe, nicht in Wartezeit: Abschnitt `# Fragen an die Projektleitung` mit `Q1`, `Q2`, … (Kontext, Entscheidung, was bis zur Antwort weitergeht, Default-Annahme). Der Worker meldet sie dem Master:

```sh
python3 tools/session.py frage melden --aufgabe a57-fragen-kanal
```

Die Meldung (`art: frage`) trägt Aufgabe, Fragennummern, Anzahl und Detail-Link; `session.py status` zeigt „wartet auf Antwort". Antworten der Projektleitung stehen direkt unter der Frage (`> **Antwort (Mensch, …):**`) oder als Mensch-Nachtrag mit `Q<N>`-Bezug; nach der Umsetzung quittiert der Worker mit `> **Verarbeitet (Worker, …):**`. Die Wache (`session.py wache`) meldet unmeldete Fragen und unverarbeitete Antworten.

## Tagesstart

`tools/tagesstart.py` fährt den Tag hoch: Es rotiert das Session-Log nach `wissen/sessions/logs/<datum>.md`, entfernt tote und beendete Sessions (Boot-ID beachten), markiert lebende untätige als `wartet` (ohne sie zu killen), zeigt eine Übersicht (letzte Aktivität, laufende Arbeiten, Aufgaben, offene Freigaben, Postfach, Git) und gibt je benötigter Session einen kopierbaren Startprompt aus.

```sh
python3 tools/tagesstart.py                 # Startprozedur
python3 tools/tagesstart.py --url https://… # App-URL zentral setzen
python3 tools/tagesstart.py --uebersicht    # nur Übersicht
python3 tools/tagesstart.py --prompts       # nur Startprompts
python3 tools/tagesstart.py --rotieren-bis 2026-11-30  # Wissens-Logs archivieren (scharf)
python3 tools/tagesstart.py --kein-index               # ohne QMD-Index-Update
```

**Die drei Logs (A58):**

- **Session-Log** `wissen/sessions/log.md`: wird beim Tagesstart nach `wissen/sessions/logs/<datum>.md` archiviert und mit Standardkopf neu angelegt (höchstens ein Tag aktiv); `--keine-rotation` überspringt das.
- **Wissens-Logs** `wissen/log.md`, `wissen/entscheidungen/log.md`: Vorwarnung in der Übersicht ab 250 KiB je Datei, mechanischer Split ab 300 KiB in aktive Teile `log-2.md`, `log-3.md` … (Split ≠ Archivieren — alle Teile bleiben aktiv und suchbar).
- **Archivieren** nur mit `--rotieren-bis <YYYY-MM-DD>` durch den Master nach bestätigtem Wellenabschluss; ohne Flag bleibt es beim Trockenlauf-Bericht (Konjunktiv „würden migriert", Vorschau-Stichtag = letzter Tag des Vormonats, Zieldateien „(geplant)", es wird nichts geschrieben). Monatsarchive liegen als `archiv/log-<YYYY-MM>.md` (`-2.md` …) neben dem Log, Einträge bis zum Stichtag wandern dorthin (atomar, Zählprobe, fortgeschrieben statt überschrieben). Exitcodes: 2 bei ungültigem Stichtag, 1 bei Schreib-/Entfernfehlern.

Nach jedem tatsächlichen Schreibvorgang löst der Tagesstart einmal je Lauf `qmd_wissen.py update` aus (best effort, Timeout 60 s); `--kein-index` schaltet das ab. Scheitert das Update, steht im Bericht „Index nicht aktualisiert – Master muss nachholen". Wissens-Logs werden nur über QMD gelesen; `qmd_wissen.py hole <dokument> --eintrag <anker>` liefert genau einen Abschnitt.

## Tagesplan

`tools/tagesplan.py` prüft und steuert den Master-Tagesplan in `wissen/sessions/tagesplan.md` (rolling Datei mit Tagesschnitten `## YYYY-MM-DD`, neuester oben; Details und Pakete stehen nur in der verlinkten Aufgabe, nicht im Plan):

```sh
python3 tools/tagesplan.py pruefen              # Validator (Exit 0/1)
python3 tools/tagesplan.py naechster            # nächster offener/blockierter Schritt
python3 tools/tagesplan.py pruefen --json       # JSON-Schema Version 1
python3 tools/tagesplan.py naechster --tag 2026-12-14 --json
```

`--tag` wählt einen Tagesschnitt (Default: `max(tage)`, neuester); `--bundle` setzt das OKF-Bundle. Exit 2 meldet Aufruffehler (ungültiger oder nicht vorhandener Tag, kein Bundle). `tagesstart.py --uebersicht` zeigt den Tagesplan-Kopf nach „Letzte Session-Aktivität“ und warnt bei fehlendem oder veraltetem Plan; `--prompts` nimmt einen Tagesplan-Abschnitt in den Master-Prompt auf. Die App zeigt den Plan lesend in der Übersicht (Nächster/Parallel/Blockiert, Link auf die Datei).

## Wissenssuche (QMD)

`setup.sh` richtet am Ende QMD (https://github.com/tobi/qmd) für `<projekt>/wissen` ein: Installation per npm/bun (global) oder projektlokal unter `.qmd/`, danach `qmd update` und — sofern möglich — `qmd embed`. Der Index liegt in `<projekt>/.qmd/` und ist gitignored. Die Sammlung heißt `wissen`; Kontextbeschreibungen für `/aufgaben`, `/features`, `/entscheidungen`, `/projekt` und `/wellen` helfen beim Reranking.

```sh
bash /app/definitions/setup.sh /pfad/zum/projekt --wissen   # inkl. QMD
bash /app/definitions/setup.sh /pfad/zum/projekt --no-qmd   # ohne QMD
python3 /pfad/zum/projekt/tools/qmd_wissen.py info
python3 /pfad/zum/projekt/tools/qmd_wissen.py suche "Wellen Freigabe" -n 8
python3 /pfad/zum/projekt/tools/qmd_wissen.py frage $'intent: ...\nlex: ...\nvec: ...'
python3 /pfad/zum/projekt/tools/qmd_wissen.py aktualisieren
```

Die Installation ist **best effort**: Fehlt Node >= 22, npm/bun oder Netz, bleibt das Setup erfolgreich; die Suche fällt auf `rg -n` zurück. `QMD_SKIP=1` entspricht `--no-qmd`, `QMD_SKIP_EMBED=1` überspringt nur die Embeddings. Der Skill `qmd-wissenssuche` wird projektlokal unter `.opencode/skills/` und mit `--global` unter `~/.agents/skills/` installiert. Das erste `embed` lädt lokale Modelle (ca. 2 GB).

## Code-Graph (Graphify)

`setup.sh` installiert am Ende die Graphify-CLI (best effort: `uv tool install graphifyy`, Fallback `pipx install graphifyy`, sonst Hinweis) und baut den Code-Graphen `<projekt>/graphify-out/graph.json`, sofern er fehlt — `extract . --code-only` mit `GRAPHIFY_BACKEND=none`, Timeout und best effort. Der Graph ist **gitignored** und wird in `start.sh` (Schritt 6b) mit `graphify update .` inkrementell aktualisiert.

```sh
bash /app/definitions/setup.sh /pfad/zum/projekt                  # inkl. Code-Graph
bash /app/definitions/setup.sh /pfad/zum/projekt --no-graphify    # ohne Code-Graph
bash /pfad/zum/projekt/tools/graphify_setup.sh /pfad/zum/projekt --update
```

Fehlt die CLI oder der Graph, bleibt alles nutzbar — die Code-Navigation fällt auf `rg` zurück. Der Skill `graphify` (Snapshot `skills/graphify/`) wird projektlokal unter `.opencode/skills/` und mit `--global` unter `~/.agents/skills/` installiert; die verbindliche Regel steht in `AGENTS.md` („Code-Navigation (Graphify)"). Abgrenzung: Graphify = Programmiercode, QMD = `wissen/`.

## App starten (Colab)

`setup.sh` verteilt `app/` nach `<projekt>/app/`; der Server liest das Bundle über `BUNDLE_ROOT` und lauscht auf `PORT` (Default 5000). Fehlt `<projekt>/app/` noch, einmal `bash definitions/setup.sh <projekt>` ausführen.

Zelle 1 — Abhängigkeiten und Serverstart:

```python
!python3 -m pip install --quiet flask pyyaml
!BUNDLE_ROOT=/content/pmTool/wissen PORT=5000 python3 /content/pmTool/app/server.py &
```

Zelle 2 — Port im Browser freigeben (primär: neuer Browser-Tab):

```python
from google.colab import output

# Primär: sicherer, authentifizierter Colab-Link in einem neuen Browser-Tab
output.eval_js('(async () => window.open(await google.colab.kernel.proxyPort(5000), "_blank"))()')
# Fallback: output.serve_kernel_port_as_window(5000)
# Notbehelf: output.serve_kernel_port_as_iframe(5000)  (App in der Zelle)
```

Bequemer ist die Startzelle `app/start_colab.py` (A16): Sie prüft bzw. installiert `flask` und `pyyaml` bei Bedarf, startet `server.py` als Subprozess (`BUNDLE_ROOT` wird aus dem Skriptpfad abgeleitet; die Env-Variable `BUNDLE_ROOT` hat Vorrang), meldet einen belegten Port als „läuft bereits" statt doppelt zu starten und öffnet die App selbst — primär per `google.colab.kernel.proxyPort` in einem neuen Browser-Tab, Fallback `serve_kernel_port_as_window`, iframe nur Notbehelf:

```sh
python3 /content/pmTool/app/start_colab.py
```

## Desktop-Modus (optional)

`app/desktop.py` startet die App als eigenes Fenster (statt im Browser): Der
Prozess hostet dieselbe Flask-App über `server.create_app` im eigenen Prozess und
lädt die SPA von `http://127.0.0.1:<PORT>` (Default 5000). Das Bundle folgt der
bekannten Semantik (`BUNDLE_ROOT` hat Vorrang, sonst `<projekt>/wissen`).

Voraussetzung ist das **optionale** Paket `pywebview`; `setup.sh`, `start.sh` und
`verify.sh` installieren es bewusst nicht:

```sh
python3 -m pip install pywebview
python3 /content/pmTool/app/desktop.py     # oder: bash start.sh --desktop
```

Fehlt `pywebview` (oder unter Linux das GTK/WebKit-Fenster-Backend), bricht nur
dieser Start mit einer deutschen Meldung ab — der Server-/Browser-Betrieb läuft
unverändert weiter. In Colab ist der Desktop-Modus **nicht** der Weg; dort bleibt
`start_colab.py` der Start.
