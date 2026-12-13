# Master-Log / Übergabe

> Fortlaufendes Arbeitsgedächtnis der Master-Session. Bei Übergabe an eine neue
> Master-Session zuerst diese Datei lesen, dann `AGENTS.md` und den Registry-Status.

## Rolle

- Master = Controller/Dirigent: überwacht Sessions, entscheidet selbstständig,
  berichtet nur bei Handlungsbedarf, setzt **keine** Aufgaben selbst um.
- Für Arbeiten gibt der Master der Projektleitung einen Startprompt + Session-Namen;
  gestartet wird die Session von der Projektleitung.
- Worker berichten an den Master, nicht direkt an die Projektleitung.
- Prüfintervall: **2 Minuten** (Automation in der Master-Session).
- Freigabe per Chat: Sagt die Projektleitung ausdrücklich „freigegeben", darf der
  Master `freigabe: true` in der Aufgabe setzen, die Chat-Freigabe protokollieren
  und die Aufgabe zuteilen. Nie aus eigenem Antrieb.
- Sprache: Deutsch. Antworten kurz und praxisorientiert.

## Infrastruktur

- **App-URL:** `https://5000-m-s-use1b0-1suj7itqi0hlb-b.us-east1.prod.r.colab.dev`
  (Tunnel-Domain von Colab, wechselt; nach jedem Hochfahren neu in
  `/content/config.json` setzen lassen).
- **Telegram-Config:** `/content/config.json` (Felder `bot_token`, `chat_id`, `app_url`).
- **Detail-Link:** `<app_url>/#/detail/<urlencodierter Dateipfad>` – Pfad relativ zum
  Bundle, z. B. `aufgaben/a56-tagesstart.md`.
- **Telegram senden:**
  `python3 tools/telegram_send.py --config /content/config.json --session "A54 – …" --problem "…" --stand "…" --aktion "…" --datei aufgaben/a54-….md`
- **Session-IDs finden:** OpenCode-DB read-only unter
  `/root/.local/share/opencode/opencode.db`, Tabelle `session_v2`
  (`id`, `title`, `parent_id`, `time_updated`, `time_busy`, `time_idle`).
  In sandboxed Shells fehlt `OPENCODE_SESSION_ID` → `--session <ID>` explizit mitgeben.
- **Push in eine Session:** `opencode run --session <ID> "<Text>"`
  (Nachricht positional, **kein** `-p`!) – im Hintergrund ausführen.
- **Unterbrechen:** Code-Mode-Tool `tools.opencode.session.interrupt({sessionID})`.
- **Container:** nur **2 CPUs**. Mehrere volle Test-Suiten/`verify.sh` parallel
  erzeugen Load 5–7. Strategie: höchstens zwei schwere Sessions gleichzeitig,
  weitere pausieren und in der Aufgabe dokumentieren; unter Load ~3 wieder starten.

## Suchreihenfolge (verbindlich)

1. Wissensfragen zu `wissen/`: `python3 tools/qmd_wissen.py suche|frage …`, nur Treffer lesen.
2. Code-Fragen: `graphify query|def|outline …`.
3. `rg -n …` nur als Fallback.
4. `ctx_search` nur für gespeicherte Tool-Ausgaben/Kontext, nicht als Projekt-Suche.

## Session-Registry (Stand 2026-12-13, vor Master-Übergabe)

| Name | Session-ID | Zustand |
|---|---|---|
| Master (neu, ab 2026-12-13 07:15) | `ses_d91c0b9e7ffe4Npznhs1Vi7nbJ` | aktiv; alter Eintrag `ses_d925d8779ffeBzIIOgGMOPiiki` entfernt |
| A50 – Sperr-Durchsetzung | `ses_d926e7bb6ffea6T9rBrEICFc7u` | **beendet 08:12** – Neustart nach Merge |
| A51 – Datei-Locks | `ses_d92604f06ffeBlVhFnaOSO5uE3` | **beendet bis A50-Merge** (07:36, war 3 h untätig) |
| A53 – Status-Rücksetzung offen | `ses_d9268761dffebjIyrjqph5FjGN` | **beendet bis A50-Merge** (07:36, P3 wartet) |
| A54 – Master-Worker-Protokoll | `ses_d92370a84ffeTQn51g02MOuwk7` | **beendet 08:12** – Neustart nach Merge |
| A56 – Tagesstart | `ses_d921a7f32ffeT8TqkoWY7VWNs5` | **beendet 08:12** – Neustart nach Merge |
| A57 – Fragen-Kanal | `ses_d9212280dffej0lI8XoA475zok` | **beendet 08:12** – Neustart nach Merge |

A55 (`ses_d92331172ffeFcgEayWGwusruJ`) ist abgeschlossen (Commit `b312703`), die
Session wurde aus der Registry entfernt; das Fenster ist geschlossen.

## Offene Punkte / Blocker

1. **A50-Merge:** Kandidat `a50-main-merge = c3a06fc` (Basis `main 432794b`,
   konfliktfrei, Tests grün: 234 tools, 62 start, 62 session/claim/agents,
   10 Verteilung). Nach weiteren Commits auf `main` (zuletzt `37ab41d`) muss der
   Kandidat neu berechnet werden. Merge erst, wenn der Hauptbaum sauber ist:
   `git -C /content/pmTool merge --ff-only a50-main-merge`.
   Danach A51 und A53 anstoßen.
2. **Hauptbaum dirty:** uncommittete Arbeit von A54/A56/A57 (session.py, README,
   Spiegel, telegram_send.py …). Commit-Entscheidung an A54: zuerst exklusive
   Dateien, dann gemeinsame Dateien nach A56/A57; Notfall-Sammelcommit statt
   Arbeit verlieren.
3. **A57** pausiert wegen CPU-Last; neu starten, wenn Load unter ~3 und A56/ A54
   einen Lauf beendet haben.
4. **Regel-Lücke:** `session_abgleich` gibt Sperren toter Sessions nur unter
   `wissen/sessions/sperren` frei, echte Aufgaben-Sperren liegen unter
   `wissen/aufgaben/.sperren` → an A51 gemeldet.
5. `claim` erwartet den exakten Aufgaben-Dateistamm (`a51-datei-locks`);
   `uebergabe` akzeptiert auch Kennungen (`A51`). Eingabe inkonsistent.

## Erledigte Festlegungen (Regeln in AGENTS.md, beide byte-identisch)

- Master-Worker-Koordination (Master dirigiert, Worker berichten).
- Fragen-Kanal: Fragen in die Aufgabe, nicht warten, Master verlinkt per Telegram.
- Tagesstart & Benachrichtigungs-Disziplin (Log-Rotation, Session-Bereinigung,
  Telegram nur bei Handlungsbedarf, App-URL zentral).
- Abschluss-Meldung: fertige Session → Telegram „Fenster schließen".
- Freigabe über App **oder** ausdrücklichen Chat-Auftrag an den Master.

## Neue Aufgabe beim Übergang

- **A57** Fragen-Kanal (pausiert) und **A56** Tagesstart laufen.
- A54/A55-Regeln waren zuletzt: 2-Minuten-Prüfintervall (Commit `37ab41d`).

## Automation

- Alte Automation „Master-Statuskontrolle (2 min)" (`aut_26e2c44920019ezEL7gyQvNqbY`,
  Ziel alte Master-Session) ist **pausiert**.
- Neue Automation „Master-Statuskontrolle (2 min)"
  (`aut_26e421f66001C9Xm9iwTtKHu0Q`, alle 2 Minuten, Ziel
  `ses_d91c0b9e7ffe4Npznhs1Vi7nbJ`): Heartbeat, Registry, Sperren, Postfach,
  CPU-Last; pausiert schwere Test-Sessions über Load ~4, startet sie unter ~3 wieder.

## Übergabe an neuen Master (2026-12-13 07:15)

- Übernommen von `ses_d925d8779ffeBzIIOgGMOPiiki` (Status `beendet`); Eintrag und
  Postfach (archiviert unter `wissen/sessions/archiv/`) entfernt.
- **CPU-Lage:** Load 3.94/4.31/4.74 bei 2 CPUs. Schwer lastet nur A56
  (`verify.sh`, pytest definitions/app 8 min + verschachtelter Lauf). A57 ist
  bereits pausiert, A54 läuft leicht. → Keine weitere Session pausiert:
  nur *eine* schwere Test-Session aktiv; A57 bleibt pausiert, bis Load < ~3 und
  A56/A54 einen Lauf beendet haben.
- **A57:** um 07:30 erneut pausiert (`session.interrupt`) – die Projektleitung hat
  Serialisierung angeordnet, weil A54/A56/A57 im selben Arbeitsbaum arbeiten und
  sich bei gemeinsamen Dateien blockieren. Reihenfolge: A56 abschließen →
  A57 fortsetzen → A54 Koordinations-Commit → A50-Merge → A51/A53.
- **A56-Commit:** Entscheidung um 07:21 an A56 gepusht – kein Sammelcommit; nach
  grünem verify nur A56-exklusive Dateien committen, gemeinsame übernimmt A54.
- **A51/A53** um 07:36 in der Registry beendet (seit 04:29 untätig, warten nur auf
  den Merge). Fenster können geschlossen werden; Wiederaufnahme nach dem Merge.
- **A50-Merge:** noch nicht möglich – Hauptbaum ist dirty (A54/A56/A57-Arbeit,
  28 geändert, 18 untracked). Kandidat `a50-main-merge = c3a06fc` (Basis 432794b)
  muss gegen `main 21e994e` neu berechnet werden, sobald committet ist.
- **A51/A53** warten weiterhin auf den A50-Merge.
- **Neue Nutzer-Aufgaben:** keine in `wissen/aufgaben/` gefunden (Prüfung git status).

## Registry bereinigt (2026-12-13 08:19)

- Projektleitung hat alle Session-Fenster geschlossen. Registry-Einträge von A50, A54, A56, A57 entfernt, Postfächer archiviert (`wissen/sessions/archiv/`), verwaiste Sperren unter `wissen/aufgaben/.sperren/` gelöscht. Nur der Master ist registriert.
- Neustart der Worker erfolgt später gemeinsam mit der Projektleitung (Reihenfolge: A56 → A57 → A54 → A51/A53 nach dem A50-Merge).
