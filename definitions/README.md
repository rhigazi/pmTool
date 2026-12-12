# OpenCode-Definitionen (Single Source of Truth)

Dieses Verzeichnis bündelt **alle** OpenCode-Definitionen des Projekts. Damit starten ein neuer Container oder ein neues Projekt nicht bei Null.

## Inhalt

| Pfad | Inhalt |
|---|---|
| `AGENTS.md` | Projektregeln & PM-Workflow (wird von OpenCode automatisch geladen) |
| `agents/` | Subagenten: `planner`, `coder`, `reviewer`, `tester`, `documenter` |
| `opencode.jsonc` | Projekt-Konfiguration: Hauptagenten-Modell `opencode/deepseek-v4.1-flash-free` |
| `wissen-vorlage/` | Gerüst der OKF-Wissensdatenbank (Index, Log, Features, Aufgaben, Phasen, …) |
| `skills/` | Skill-Snapshots: `okf-knowledge-base`, `duckdb-docs`, `qmd-wissenssuche`, `graphify` — werden projektlokal nach `.opencode/skills/` und mit `--global` nach `~/.agents/skills/` verteilt |
| `tools/` | Werkzeuge der Vorlage: `telegram_send.py`, `neues_projekt.py`, `qmd_wissen.py` (QMD-Suche), `qmd_setup.sh` (QMD-Installation/Index), `graphify_setup.sh` (Code-Graph) + Tests — wird nach `<projekt>/tools/` verteilt (Quelle; `<projekt>/tools/` ist nur die Kopie) |
| `app/` | SPA-App: Flask-Server (`server.py`), Desktop-Start (`desktop.py`, optional mit pywebview), Fachmodule, `static/` und Tests — wird nach `<projekt>/app/` verteilt |
| `setup.sh` | Installiert alles in ein Projekt / einen Container (inkl. `tools/`, `app/`, `definitions/verify.sh`, `definitions/wissen-vorlage/` und pytest) |
| `verify.sh` | Setup-Test: prüft Vollständigkeit und Funktion (nach Container-Neustart ausführen) |

## Modellzuordnung

| Rolle | Modell | Wo definiert |
|---|---|---|
| Projektmanager (Hauptagent) | `opencode/deepseek-v4.1-flash-free` | `opencode.jsonc` (`model`) |
| Subagenten (planner, coder, reviewer, tester, documenter) | `opencode/deepseek-v4.1-flash-free` | `agents/*.md` (Frontmatter `model`) |

Die Subagenten erben das Modell der Session nicht mehr — die Zuordnung ist explizit. Varianten (z. B. `#high`) können bei Bedarf im jeweiligen Agent-Frontmatter ergänzt werden.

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
