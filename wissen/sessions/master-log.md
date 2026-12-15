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

## Zentraler Tester statt doppelter Vollketten (2026-12-13, Projektleitung)

- A56 und A57 laufen parallel (A57 nur eigene Dateien, bis A56-Commit gemeldet).
- **Keine doppelte volle Testkette:** A57 fährt in P8 **kein** eigenes `verify.sh`/keine
  komplette Root-Suite (Master-Weisung per Push an `ses_d90f1a207ffeQDlNl0v4iwDZmm`),
  nur fokussierte A57-Tests. A56s laufender Verify ist die Baseline.
- Danach organisiert der Master **einen** zentralen Tester-Lauf über den kombinierten
  Stand (A56+A57) vor dem A54-Koordinations-Commit — ein Tester kontrolliert, was getestet wird.
- **Präzisierung (Projektleitung):** Jeder testet nur Code, den er selbst geschrieben hat
  (fokussiert). Die volle Kette läuft **nur einmal zentral unmittelbar vor dem Push** ins Repo.
  Lokal committen erlaubt, Push erst nach grüner Zentralkette + Master-Freigabe.
  Weisungen an A56 (`ses_d9108b143ffeZRKBWkGPRf3DtE`) und A57 (`ses_d90f1a207ffeQDlNl0v4iwDZmm`) gepusht.
- Neu angelegt: **A58** Log-Archivierung (`521b2be`, `freigabe: false`, Planung später).

## A56 lokal fertig + Master-Registry-Fix (2026-12-13, ~11:34)

- A56: `0322f50` lokal committet (ahead 1, **nicht gepusht**), nur A56-exklusive Dateien;
  fokussierte Tests je Seite 21 passed, Reviewer ohne kritische/wichtige Befunde.
- `verify.sh`-Baseline Schritt 4 **vorbestehend rot** (seit `c5de91e`): Fixture kopiert nur
  `telegram_send.py` + Test, `telegram_send.py:162` importiert `tagesstart` → `ModuleNotFoundError`.
  Unabhängig vom sys-Fix; Behebung bei der gemeinsamen Datei (A54-Koordination / zentraler Lauf).
- **Master jetzt registriert:** `ses_d910c3f0dffedZ7GbJkFQoo6zI` (Name „Master“). Damit ist der
  Worker-Postfach-Versand an den Master wieder möglich; die alte ID `ses_d91c0b9e…` im Log oben
  ist veraltet. Worker melden an `ses_d910c3f0dffedZ7GbJkFQoo6zI`.
- **Nachbar-Regel (Projektleitung, Präzisierung):** Wer ein Modul berührt, testet fokussiert
  auch die direkt beeinflussten Nachbarmodule mit und meldet das Ergebnis; ansonsten nur
  eigener Code. Fixes nur in eigenen Dateien — Nachbar-/Gemeinschafts-Fixes über Master/A54.
  Volle Kette unverändert nur zentral vor dem Push. A57: Parallel-Beschränkung aufgehoben
  (A56 lokal committet `0322f50`), P2/P4-Dateien jetzt bearbeitbar; A56 läuft Nachbar-Tests
  zu `tagesstart` nach.
- **A58-Übergabe erhalten** (Postfach `art: auftrag`, Fragen-Session, quittiert): Nach A56-Abschluss
  planner-Feinsplanung beauftragen (an A56-Session gepusht), dann Freigabe bei Projektleitung
  einholen; erster echter Archiv-Lauf erst nach gesonderter PL-Freigabe nach W3 (AK-9).
  A56-Stand final: `07b21ad` lokal (ahead 1), Nachbar-Tests Telegram 42 passed / Fixture 1 failed (vorbestehend).
- **Baseline-Verify (11:25) beendet:** Nach 12 Min. praktisch ohne CPU-Fortschritt im Hauptprozess
  abgebrochen (nested tmp-Läufe können kurz nachlaufen); ersetzt durch den zentralen Lauf vor Push.
- **Prozess-Abweichung Push (~11:38):** Die Fragen-Session hat `07b21ad` (A56) + `0ef5417` (A58-Vermerk)
  ohne Zentral-Lauf nach `origin/main` gepusht (dort jetzt HEAD). Inhaltlich unkritisch (fokussiert grün,
  Fixture-Befund vorbestehend), aber Regel „volle Kette nur vor Push" verletzt. Stopp-Weisung an Fragen-Session
  und A57 gepusht; weitere Pushes erst nach Zentral-Lauf + Master-Freigabe. A58-Feinplanung läuft via A56-Planner.
- **Zentral-Lauf A56+A57 fertig (12:42):** Root `6 failed, 2190 passed, 40 skipped` (1676 s), verify Exit 1
  (Schritte 4+7 rot, keine Drift). Alle 6 = vorbestehende Verify-Fixture-Kette (t3/t4/t10, t5b/t13,
  test_neues_projekt), keine A56/A57-Rotstellen. A57 lokal `101bdcc`+`5060b23` (ahead 2, nicht gepusht).
  Entscheidung der Projektleitung angefragt (Telegram): (a) Fixture-Fix via A54 + neuer Zentral-Lauf vor Push,
  oder (b) dokumentierte Ausnahme-Push. Bis dahin kein Push, A54-Tabu bleibt.
- **PL-Entscheid 1a + A58 Gate B (12:52–12:53, Fragen-Session-Postfach, alle quittiert):** Option 1a —
  Fixture-Fix durch A54 (Tabu nur dafür aufgehoben, Auftrag an A54-Session gepusht), danach **ein** neuer
  Zentral-Lauf, Push erst danach + Master-Freigabe, keine Ausnahme. A58: Gate B erteilt (`freigabe: true`
  gesetzt, Chat-Freigabe in Aufgaben-Ergebnissen + Entscheidungslog protokolliert; Defaults Session-Archiv +
  Schema bestätigt); Umsetzung erst nach Gate A (gepushter Stand nach Fix + Lauf). Q1/Q2 A54 entschieden
  und verarbeitet (zusammenführen; T7d verbindlich).
- **Fixture-Fix fertig + neuer Zentral-Lauf (13:32):** A54 lokal `9772c14` (nur
  `test_neues_projekt.py`+Spiegel: `verify_kopie_bauen` kopiert jetzt telegram_send+tagesstart+session;
  Ursache aller 6 = Importkette in Fixtures), 6 fokussiert grün (Coder+Tester), kein Push. Neuer zentraler
  Lauf über A57-Tester angestoßen (Root + verify, ein Lauf vor Push); Push-Freigabe und A54-Tabu-Aufhebung
  erst nach dessen Ergebnis. A54/A56/A57 warten bis dahin.

## Gesamtstatus 14:53 (Statusbericht an PL via Fragen-Session)

- **Gepusht (origin/main = 9772c14):** A56-Fix, A57 komplett (abgeschlossen/released), A54-Fixture-Fix.
  Zentral-Lauf 14:13 grün bestätigt diesen Stand (Root 2196 passed, verify Exit 0).
- **Lokal (ahead 7):** A54 P6 `8c11cd3`, P5 `b7b92bd`, P7 `109c388`, P3 `038ab3e`, P9-Doku `76d5852`;
  A58 P1 `264ad8c`, P2 `7015f82` (Pause vor P3).
- **Läuft:** A54-Zentral-Lauf seit 14:33 nur **vorläufig** (A58 schrieb bei der Sammlung von P2 mit;
  2 F bisher, Tester-Klassifizierung ausstehend). Designierter sauberer Pre-Push-Lauf auf HEAD `7015f82`
  folgt direkt danach auf ruhigem Baum (A58 pausiert, A54 ohne Schreibzugriffe).
- **Gates:** A58 Gate A erfüllt (Push), Gate B erteilt (`freigabe: true`). Einziger aktiver Blocker für
  A58 P3+ ist die Master-Pause bis zum sauberen Lauf; danach P2-Review/Test nachholen, AGENTS-Paket
  koordiniert nach A54-P7/Push.
- **Push:** bleibt gesperrt bis sauberer Lauf Exit 0 + Master-Freigabe (keine Ausnahme, PL 1a).
  Reihenfolge: Vorlauf-Ende → sauberer Lauf → Push (A54 pusht Ahead-Kette) → A54-Abschluss + A58 P3+.
- **Neuer Zentral-Lauf GRÜN (14:13):** Root `2196 passed, 0 failed` (1598 s), `verify.sh` Exit 0 (9/9,
  keine Drift) — alle 6 Fixture-Rotstellen beseitigt. Master-Push-Freigabe an A57 erteilt (3 Commits:
  `101bdcc`, `5060b23`, `9772c14`); A54-Tabu aufgehoben mit ahead-0-Guard (Start erst nach Push). Danach
  meldet A57 Push + Release; A58-Gate A ist mit dem Push erfüllt (Umsetzung durch A56-Session auf Master-Anweisung).
- **A54-Zentral-Lauf nur vorläufig (14:33 gestartet):** A58 schrieb parallel P2 (Commit `7015f82` um 14:39,
  danach harte Pause bis zur Master-Meldung). Der Lauf gilt damit nur als Signal; der designierte Pre-Push-Lauf
  wird auf ruhigem Baum (A54+A58-Stand inkl. `7015f82`) neu gefahren. Push bleibt bis dahin gesperrt.
- **Vorlauf-Ergebnis + designierter Lauf (15:16):** Vorläufiger Lauf: pytest `2 failed/2219 passed`
  (nur t5b/t13 aus dem A58-Mid-Run-Stand; Nachlauf auf `7015f82` = 2 passed), `verify.sh` Exit 0.
  Designierter sauberer Pre-Push-Lauf an A54-Tester beauftragt (zuerst Doku-Koordinations-Commit nur
  A54/A57-Aufgaben + Entscheidungslog, dann EIN Lauf Root+verify auf ruhigem Baum, A58 pausiert).
- **Designierter Lauf GRÜN + Push-Freigabe (15:58):** Auf HEAD `f1896fc`: Root-pytest Exit 0
  (2234 passed, 1624 s), `verify.sh` Exit 0 (9/9), A58-mtimes vor=nach unverändert — vom Master
  eigenständig an den Logs verifiziert, Postfach-Nachricht quittiert. Push-Freigabe an A54 erteilt
  (ahead 8 pushen, ahead-0-Beleg per Postfach, dann A54-Abschluss). A58-Pause danach aufheben.
- **Push + A54-Abschluss + A58-Start (15:59):** Push `9772c14..f1896fc` Exit 0 (ahead 0, lokal
  verifiziert), A54-Sperre frei, Aufgabe abgeschlossen (Abschluss-Pflege + sessions-Logs +
  master-log bewusst uncommitted für nächsten Sync-Commit), Telegram „Fenster schließen" an PL.
  A58-Pause aufgehoben (P2-Gegenprüfung, dann P3+; A58-Datei bereits wieder in Arbeit).

## Tagesschluss 2026-12-13 – Übergabe an den nächsten Tag

**Heute erreicht (gepusht, `origin/main` = `f1896fc`, ahead 0 nach Push):**
- A57 (Fragen-Kanal) abgeschlossen und gepusht; A56-`sys`-Crash per TDD gefixt.
- A54-Fixture-Fix (`9772c14`, PL-Option 1a) + A54 P5-T7d/P6-T8d/P7 (Q1 Option b: AGENTS-Abschnitte
  vereint)/P3-Spike/P9-Doku; Aufgabe A54 abgeschlossen, Sperre frei, Session `fertig`.
- Designierter zentraler Pre-Push-Lauf auf ruhigem Baum **grün** (Root-pytest 2234 passed Exit 0,
  `verify.sh` 9/9 Exit 0, HEAD `f1896fc`) → Push-Freigabe durch Master → ahead-8-Kette gepusht.
  Testregel gilt weiter: jede Session testet nur eigenen Code + Nachbarn; volle Kette nur einmal
  zentral vor einem Push (Tester), kein Ausnahme-Push.

**Lokaler Stand bei Tagesschluss:**
- `ahead 1` gegen origin: `16931f4` A58 P2-Fix (Kopfkonflikt, Reviewer-kritisch behoben, Tests 31
  je Seite). **Nicht pushen** ohne neuen zentralen Lauf + Master-Freigabe.
- A58: P1+P2 umgesetzt/committet (`264ad8c`, `7015f82`, `16931f4`), P3 (Archivieren nach Stichtag,
  AK-12 Archiv-Teil) war in Arbeit → Parkpunkt durch A56-Session zum Tagesschluss (Meldung folgt,
  Nachtrag unten). A58 läuft in der A56-Session (`ses_d9108b143ffeZRKBWkGPRf3DtE`), Sperren:
  `a56-tagesstart.lock`, `a58-log-archivierung.lock`.
- Uncommitted (bewusst, nächster Sync-/Koordinations-Commit): A54-Abschluss-Pflege
  (`a54-master-worker-protokoll.md`), `wissen/sessions/log.md`, dieses `master-log.md`, ggf.
  A58-Parkpunkt-Dateien der A56-Session.

**Offene Aufgaben (52/58 abgeschlossen):** A58 (läuft, s. o.), A39 (Phase 6 Testrunde S1–S16
ausstehend), A50 (Sperr-Durchsetzung, F4/F5/F7/F8 lt. Aufgabe), A51 (geplant, freigegeben),
A53 (P3 wartet auf A50-Merge), A56 (formal noch „in Umsetzung", Code bereits gepusht).

**Sessions/Fenster:** A54 `fertig`, A57 `fertig` → schließbar. A56/A58 nach Parkpunkt-Meldung
schließbar. Fragen-Session (`ses_d91050a25ffePiDJaKGNyS56q8`) idle → schließbar. Master-Session
am Tagesschluss mit schließen; neuer Tag startet über Tagesstart (s. u.).

**Nächster Tag (Reihenfolge):**
1. `python3 tools/tagesstart.py` (Master) auswerten; ggf. `--url <Basis>` setzen (`app_url` fehlt
   in `/content/config.json`, Detail-Links sonst nur Pfade). Session-Log-Rotation erfolgt dort.
2. A56-Session A58-Parkpunkt entgegennehmen → A58 ab P3 fortsetzen (Plan P1–P13 in
   `wissen/aufgaben/a58-log-archivierung.md`), fokussiert testen.
3. Erst wenn A58 fertig: EIN zentraler Lauf (Root + `verify.sh`, Tester) → bei Grün Master-Push-
   Freigabe; dabei Sync-Commit der o. g. uncommitted Doku mitführen.
4. Danach A39/A50/A51/A53/A56-Status mit PL klären (Reihenfolge/Freigaben weiterhin in den
   Aufgabendateien; `freigabe` setzt nur die Projektleitung).

**Infrastruktur:** QMD-Index aufgebaut (82 Doku., ohne Embeddings), Graphify-CLI 0.9.129 + Graph
gebaut. Telegram-Konfig: `/content/config.json` (Versand mit `--config /content/config.json`).
Keine offenen PL-Fragen (A54 Q1/Q2 beantwortet+verarbeitet).
- **A58-Parkpunkt (16:23, vom Master verifiziert):** P3 fokussiert grün zu Ende geführt
  (`test_log_rotation` 42 passed je Seite — Master-Kurzcheck definitions 42 passed —, Nachbar
  `test_tagesstart` 21 passed), lokal committet `3fc2d55` (ahead **2** gesamt inkl. `16931f4`,
  **kein Push**), A56-Arbeitsstatus `wartet`/geparkt, Parkvermerk in der A58-Aufgabe
  (`aktuell` + Tagesschluss-Logzeile). Nächster Schritt morgen: P3 Review/Test-Gegenprüfung,
  dann P4 Atomarität. Diese Tagesschluss-Doku (master-log, sessions/log, A54-Abschluss) wird
  lokal als Sync-Commit gesichert (kein Push ohne zentralen Lauf); danach alle Fenster schließbar.
- **Nachtrag Tagesschluss (16:26):** Postfach-Nachricht der Fragen-Session quittiert: Aufgaben-
  Vorschlag **A59: AGENTS.md verschlanken (3-Schichten-Modell)** (PL-Auftrag 2026-12-13, noch keine
  Datei angelegt/freigegeben). Morgen beim Tagesstart: als A59 annehmen (Kennung+Titel+Datei
  `a59-…md`), `planner`-Inventur beauftragen, PL-Freigabe einholen; offene PL-Entscheidungen:
  (a) Push der ahead-3-Kette heute per Zentral-Lauf oder morgen nach A58, (b) Z62/Z64-„sofort
  pushen" vs. Zentral-Lauf+Master-Freigabe (PL 1a) — welche Fassung gilt, (c) A59 nimmt das
  AGENTS.md-Paket auf (statt A58-P11) oder A58 behält seine kleinen AGENTS-Änderungen und A59
  verschlankt danach. Keine parallelen AGENTS-Edits.
- **PL-Entscheid Push noch heute (16:28):** Projektleitung ordnet an, noch am Tagesschluss zu
  pushen — beim Schließen des Containers ginge die nur lokale Arbeit verloren. Umsetzung
  regelkonform: EIN zentraler Lauf (Root-pytest + `verify.sh` via A56-Tester) auf dem Push-HEAD,
  danach Master-Freigabe + Push mit Beleg; Fenster erst nach dem Push-Beleg schließen.
- **PL-Entscheid Backup-Branch statt Nachtlauf (16:32):** Sicherung über Branch
  `sicherung/tagesschluss-2026-12-13` auf dem aktuellen HEAD (inkl. dieser Zeile) pushen;
  kompletten zentralen Lauf **morgen** auf dem Main-HEAD fahren und erst nach Grün nach `main`
  pushen (kein Merge ohne Lauf). Der heute gestartete Lauf wird verworfen (Container-Schließung).
  Danach Fenster schließbar; A59-Annahme + A52/A39/A50/A53/A56-Klärungen morgen beim Tagesstart.
- **Push + Startfreigaben (14:15):** A57 gepusht (`9772c14`, ahead 0), Sperre freigegeben, Aufgabe abgeschlossen
  (Vermerk uncommittet für A54-Koordination). A54 hat das Ahead-0-Gate selbst geprüft und mit P6-T8d gestartet.
  A58-Umsetzung an A56-Session beauftragt (Gate A erfüllt; AGENTS.md-Paket erst nach Absprache mit A54-P7).

## Tagesstart 2026-12-14 (neuer Master)
- **Stand wiederhergestellt:** `origin/main` stand nur auf `f1896fc`; der echte letzte Stand liegt auf
  `sicherung/tagesschluss-2026-12-13` @ `35630b0` (5 Commits voraus: A58 P2-Fix `16931f4`, A58 P3
  `3fc2d55`, Tagesschluss `a1e439e`, PL-Entscheide `0528986`/`35630b0`). Arbeitsbaum auf diesen Branch
  gestellt; lokaler `main` bleibt unverändert (kein Merge vor grünem Zentral-Lauf).
- **Umgebung:** Container neu → Registry leer, keine Sperren, kein QMD-Index, kein Graphify-Graph.
  Die Modell-Umstellung von heute früh (`opencode-go/deepseek-v4.1-flash` in Config/Agenten/Doku +
  Entscheidungslog-Eintrag 2026-12-14) lag uncommittet im Baum; wiederhergestellt, nicht committet.
- **Tagesstart:** Session-Log nach `wissen/sessions/logs/2026-12-14.md` rotiert (99 Einträge vom 13.12.).
  Ein erster Lauf hatte noch den alten main-Log rotiert → verworfen und auf dem richtigen Stand neu gefahren.
- **A58 beauftragt:** neue Session `ses_d8dae9613ffeu0hsilbVVRh467` (Rolle coder), Postfach-Auftrag +
  Push; sie hält die Sperre `a58-log-archivierung` bereits. Auftrag: P3-Gegenprüfung → P4 → P5–P10,
  P11 nur Doku (AGENTS-Teil pausiert bis A59-Entscheid), P12/P13 nur mit Freigabe; kein Push, keine
  volle Root-Suite/`verify.sh` (läuft zentral vor dem Push).
- **Master registriert:** `ses_d8db526efffeUj92LZd4HqtS5D` (Rolle PM) — Meldungen der Worker dorthin.
- **Nächste Schritte:** A58-Strang abwarten → EIN zentraler Lauf (Root + `verify.sh`) auf dem
  Backup-HEAD → bei Grün `main` fast-forward + Push inkl. Sync-Commit (A58-Doku, master-log,
  Session-Logs, Modell-Umstellung).
- **Offen bei der Projektleitung:** A59 annehmen (AGENTS.md verschlanken, 3-Schichten-Modell) und
  entscheiden, ob A59 das AGENTS-Paket übernimmt (Default: ja, A58-P11 nur Doku). **A50 F1–F3**
  (Durchsetzung/API-409/UI) fehlen weiterhin in `main` → blockiert A53-P3.

## 2026-12-14 — Datensicherung gegen Absturz

- **Auftrag der Projektleitung:** „Lass zwischendurch eine Datensicherung machen, wenn alles abstürzt war alles für die Katz."
- **Neu:** `definitions/tools/sicherung_wip.sh` (+ Spiegel `tools/sicherung_wip.sh`). Sichert (1) den committeten Stand per Push des aktuellen Branches und (2) uncommittete/untracked Arbeit als WIP-Snapshot (`git stash create`) auf `refs/heads/sicherung/wip` — **ohne** den Arbeitsbaum anzufassen. Ignorierte Dateien (`.env`, `config.json`) bleiben außen vor.
- **Lauf:** alle 15 Minuten per Hintergrund-Loop (`bash tools/sicherung_wip.sh --leise`, Log `/tmp/opencode/sicherung.log`); erster Lauf 08:11:39 ok. Zusätzlich einmalig `tar.gz` unter `/content/backups/`.
- **Grenze:** Der Loop lebt im Container und startet nach einem Neustart nicht von selbst — dann einmal `bash tools/sicherung_wip.sh` ausführen (oder in `start.sh` aufnehmen, offen).

## 2026-12-14 — Tagesplan übernommen (A60 P1/P2 + P4-Regel)

- A60-P4 hat die Tagesplan-Regel in die Root-`AGENTS.md` gesetzt (Master führt den Plan, Worker nie; Befehle `tagesplan.py pruefen|naechster`).
- `wissen/sessions/tagesplan.md` auf den echten Stand gebracht: 10 Schritte (A58-P13 läuft, A60-P4 läuft, A53-P3 wartet auf Review, A56 läuft, A39 offen, zentraler Lauf + A51 + A60-P3/P5/P6/P7 blockiert). `pruefen` → `OK: 10 Schritte, keine Befunde`, `naechster` → A39.
- Bestandstest nachgezogen (A53-P3 ist durch die A50-Abnahme entsperrt, Parallelität jetzt A58↔A60-P4) — 4 passed, Spiegel `tools/tests/` identisch.

## 2026-12-14 — Crash-Recovery: Backup-Stand zurückgeholt
- **Befund:** Das System ist abgestürzt, der Container wurde neu aufgesetzt. Das lokale Repo war ein frischer
  Klon von `origin/main` (`f1896fc`) — `main` lag **68 Commits** hinter der Arbeit. Verloren war nichts:
  `sicherung/tagesschluss-2026-12-13` (`4927f7a`, letzter Commit-Stand: A58 P4–P10, A59 abgenommen,
  A60 P1/P2/P4, A53-P3, A50 abgenommen) und `sicherung/wip` (`dca9b5b`, Snapshot 09:57:17Z) waren gepusht.
- **Wiederhergestellt:** lokaler `main` per Fast-Forward auf `4927f7a`; WIP-Snapshot als `git apply --3way`
  eingespielt und als `976987c` committet — enthält **A51 P1/P2** (Datei-Sperren in `session.py`/`session_abgleich.py`)
  und **A58 P13** (App-Archiv in `okf_bundle.py`/`overview.py`/`projekt.js` + Tests). Zusätzlich nach
  `origin/sicherung/restore-2026-12-14` gepusht (kein Push nach `main`).
- **Verworfen:** die im WIP-Stand enthaltene Session-Log-Rotation (Kopfzeile weg, Archivdatei war untracked und
  damit nicht im Snapshot). Der volle Log-Inhalt bleibt in `4927f7a`; die Rotation läuft beim nächsten Tagesstart
  regulär.
- **Registry:** leer (neuer Container) — Master neu registriert, keine Sperren, kein Postfach.
- **Zentraler Lauf:** auf `976987c` gestartet (Root-Suite + `definitions/verify.sh`); Ergebnis wird hier nachgetragen.
  Push nach `main` nur mit ausdrücklichem Auftrag der Projektleitung.
- **Fragen beantwortet:** A56 Q1–Q5 und A39 Q1–Q6 (Antworten in den Aufgaben-Dateien). A39 steht jetzt als
  Schritt 10 im Tagesplan.
- **Benötigte Sessions:** A58 (P13-Nachlauf), A51 (P3–P7) parallel; danach A56 (tagesstart.py), dann A60-P3/P5;
  A53 nur noch Abschluss nach grünem Lauf; A39-Runde am Ende mit der Projektleitung.

### Crash-Recovery — zentraler Lauf und Push (2026-12-14, ~14:50)
- **Lauf 1** auf `976987c` (Root-Suite + `verify.sh`, 35 min wegen paralleler Worker-Läufe): **2549 passed,
  2 failed** — beide selbst verursacht: `test_tagesplan_bestand::test_t1` verlangt A58↔A60-P4 als beidseitige
  Parallelität (mein umgebauter Plan hatte sie entfernt), `test_verteilung::test_t10` (verify.sh im Dev-Repo)
  fällt darauf mit. Tagesplan repariert (`31ae7ca`), Bestandstest 4 passed, `pruefen` OK.
- **Push:** `main` per ausdrücklichem PL-Auftrag von `f1896fc` auf `31ae7ca` gepusht (70+1 Commits). Damit ist der
  Tagesstand auf GitHub; ein weiterer Container-Reset kostet nichts mehr.
- **Belastung:** A58 und A51 laufen und starten eigene Vollläufe — per Postfach gebeten, nur fokussierte Tests zu
  fahren (2 CPUs). Lauf 2 (echtes Gate) fährt der Master auf einem eingefrorenen Commit nach Welle 1.

## 2026-12-14 15:35 — Lauf 2 abgebrochen, Lauf 3 auf dem Endstand

- **Entscheidung der Projektleitung:** „mach es" — Lauf 2 (35+ min, 98 %, Stand `0e47faa`, 1 unbekannter Fehlschlag bei ~94 %) abbrechen und den zentralen Lauf auf dem Endstand starten.
- **Lauf 3:** Worktree `/tmp/opencode/lauf2` (gleicher Pfad) auf `main` = `25c62b8` umgestellt; Root-Suite + `definitions/verify.sh` laufen ohne Worker-Konkurrenz. Logs: `/tmp/opencode/lauf3-pytest.log`, `lauf3-verify.log`, Ergebniszeilen in `/tmp/opencode/lauf3.txt`.
- **Stand `25c62b8`:** enthält A58 `63613ff`+`8e43f89`, A51 `0f236b2`, A53 `c33177f`+`d26dde0`+`5558de2`, A56 `68090fc`, A60 P3 `09b7fc7` P4 `8082731` P5 `e455439` P6 `88ce4a4` + Testfix `9a31f09`.
- **Nächste Schritte:** bei Grün Push `main`, dann Abnahme-Übergabe (A58/A51/A53/A56/A60) und A39-Runde; bei Rot Fehlername auswerten.

## 2026-12-14 16:13 — Lauf 3 rot: Ursache A60-P6 an verify.sh

- **Ergebnis Lauf 3** (Stand `25c62b8`): `13 failed, 2577 passed` in 34:42 min, Log `/tmp/opencode/lauf3-pytest.log`.
- **Ursache (klar zugeordnet):** `88ce4a4` (A60 P6) hat `definitions/verify.sh` um `tools/tagesplan.py` und `tools/tests/test_tagesplan.py` in der Projektdateien-Liste erweitert. Fixture-Projekte (reset/neues Projekt, `test_verteilung` t3/t4/t10, `test_verify_fallback`, `test_setup_verteilung`, `test_verify_graphify`) enthalten diese Dateien nicht → `verify.sh` meldet „✗ tools/tagesplan.py fehlt“ und „Unit-Tests fehlgeschlagen“. Laut A60-Aufgabe war der verify.sh-Eintrag **optional**.
- **Zweiter, kleiner Befund:** `test_tagesplan_bestand.py::test_t1_blocker_und_parallelitaet_abgebildet` erwartete für A53 `("wartet","offen","laeuft")`; nach meiner Planpflege steht A53 auf `erledigt` → Erwartung auf `("wartet","offen","laeuft","erledigt")` erweitern.
- **Auftrag:** A60 hat die Rücknahme (verify.sh) plus die Testerwartung inkl. Spiegel; fokussiert dieselben Fixture-Tests. Kein Push, Root-Verify des Masters ist nach dem Fix erneut zu fahren.

## 2026-12-14 16:35 — Tagesabschluss 19:00 geplant

- **Automation:** „Tagesabschluss 19:00" (`aut_275678223001XxFWSGghmd4Nui`), einmalig 2026-12-14T19:00 UTC, Prompt an die Master-Session.
- **Ablauf 19:00:**
  1. Stand prüfen (Lauf 4 grün? `main` gepusht? Aufgaben auf „zur Abnahme"? Sperren/Registry/Postfach).
  2. Tagesplan `wissen/sessions/tagesplan.md` abschließen, `tagesplan.py pruefen` OK, committen.
  3. Wissen pflegen: `log.md`, `features.md`, `entscheidungen/log.md`, `aufgaben/index.md`; QMD-Index und Graphify aktualisieren.
  4. Offene Punkte für morgen notieren (A39-Runde S1–S16, Claim-Scoping-Folgeaufgabe, Abnahme-Lücken).
  5. Registry bereinigen, Worktree `/tmp/opencode/lauf2` erst nach bestandenem Lauf entfernen.
  6. Kurze Tageszusammenfassung an die Projektleitung (geschafft / offen / morgen nötig), kein Push ohne grünen Lauf.

## 2026-12-15 — Neue Arbeitsweise: Aufgabe einzeln, Push je Aufgabe
- **Entscheidung der Projektleitung:** Kein Pflicht-Gesamtlauf und kein Integrations-Gate pro Aufgabe/Wellenabschluss; jede Aufgabe wird einzeln mit fokussierten Tests + direkt betroffenen Nachbartests, Review, Doku, Commit und Push abgeschlossen und auf `zur Abnahme` gesetzt.
- **Regeln angepasst:** `AGENTS.md`/`definitions/AGENTS.md`, `docs/agents/aufgaben-lebenszyklus.md`/Spiegel, `wissen/projekt/phasen.md`, Entscheidungslog, Projekt-Log. Fokussierte Regel-/Tagesplan-Tests: 38 passed, Spiegel byte-gleich, `tagesplan.py pruefen` OK.
- **Stand:** Agent 1 hat Lauf 4 (2590 passed, `verify.sh` Exit 0) und Push `c5b4fcc` abgeschlossen; A51/A53/A56/A58/A60 stehen auf `zur Abnahme`, A39 offen.
