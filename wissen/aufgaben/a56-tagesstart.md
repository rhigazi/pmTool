---
type: Task
title: "A56: Tagesstart, Session-Bereinigung und Benachrichtigungs-Disziplin"
description: "Beim Tagesstart zuerst die Master-Session aufrufen lassen: Logs auswerten, Session-Liste bereinigen, Startprompts ausgeben, App-URL zentral setzen und Telegram-Meldungen auf echte Handlungsbedarfe mit direktem Datei-Link beschränken."
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: hoch
assigned_to: planner
feature: /features/session-kommunikation.md
welle: wellen/w3.md
owner: ai
aktuell: ""
freigabe: true
---

# Ziel

Der Tag beginnt mit einer festen Startprozedur: Als erstes läuft die Master-Session. Sie wertet die Logs aus (was lief zuletzt, wer hat mitgearbeitet, wer hat abgebrochen, welche Aufgaben sind fertig), bereinigt die Session-Liste, gibt der Projektleitung für jede benötigte Session einen kopierbaren Startprompt samt Namen aus und hält die Telegram-Benachrichtigungen knapp und handlungsorientiert. Die App-URL wird nach dem Hochfahren zentral hinterlegt, damit jeder Datei-Link in Benachrichtigungen direkt funktioniert.

# Entscheidungen der Projektleitung (2026-12-13)

- **App-URL:** Sie liegt zentral in `/content/config.json` als `app_url` (gitignored, außerhalb des Repos). Die Tunnel-Domain erzeugt Colab und ändert sich; nach dem Hochfahren übergibt die Projektleitung die aktuelle URL an den Master.
- **Startprozedur:** Der Master entscheidet über die beste Form – gewählt: Skript plus verbindliche Regel.
- **Logs:** Eigene Session-Logs, sauber getrennt; das aktuelle Log wird nach jedem Start rotiert/bereinigt, damit über den Tag kein Müll mitgeschleppt wird.
- **Session-Bereinigung:** Der Master entscheidet. Sessions speichern ihren Startzeitpunkt; der Container läuft selten länger als 5 Stunden, nach einem Neustart ist die Wahrscheinlichkeit, dass alte Sessions unter demselben Schlüssel noch existieren, praktisch null. Lebende untätige Sessions werden nur markiert, nie gekillt.
- **Telegram:** Einzelne, fokussierte Nachrichten sind wichtiger als eine Sammelnachricht. Bei unverändertem Status und ohne Handlungsbedarf wird nichts gesendet; Routine-Digests entfallen.
- **Berichtskette:** Alle Sessions berichten an den Master; der Master entscheidet, was an die Projektleitung weitergegeben wird (Basis: A54).

# Akzeptanzkriterien

- **AK-1 (Tagesstart-Skript):** `tools/tagesstart.py` sammelt ohne Modellaufruf: `wissen/log.md`, das Session-Log, Registry, Sperren, ungelesene Postfächer und `git log`. Ausgabe: kompakte Übersicht mit letzter Aktivität, abgebrochenen/verwaisten Sessions, laufenden Arbeiten, fertigen und offenen Aufgaben sowie wer auf Freigabe wartet.
- **AK-2 (Log-Trennung und Rotation):** Das Session-Log wird beim Start nach `wissen/sessions/logs/<datum>.md` archiviert und das aktuelle Log geleert; weitere Log-Ströme (z. B. Telegram-Versand, Startprozedur) liegen getrennt. Keine doppelten Zeilen, bestehende Archivdateien desselben Tages werden fortgeschrieben.
- **AK-3 (Session-Bereinigung):** Registry-Einträge speichern `gestartet`, Prozessidentität und Boot-ID. Beim Start werden tote und beendete Einträge entfernt; lebende, aber untätige Sessions werden als `wartet`/`idle` markiert und bleiben sichtbar. Nach einem Container-Neustart (neue Boot-ID) gelten alte Einträge als tot. Aktive Arbeit wird nie unterbrochen.
- **AK-4 (Startprompts):** Das Skript gibt pro benötigter Session einen kopierbaren Startprompt aus, mit dem Session-Namen nach dem Schema `<A-NN> – <Kurztitel>` bzw. `Master – Session-Koordination`. Der Prompt enthält Registrierung, Claim, Freigabe-Gate, Postfach-Pflicht und Berichtsformat.
- **AK-5 (App-URL und Links):** Das Skript kann `app_url` setzen (`--url <Basis>`), ohne andere Konfigurationswerte zu verändern. Detail-Links werden als `<app_url>/#/detail/<urlencodierter Dateipfad>` gebaut (Pfad relativ zum Bundle, z. B. `aufgaben/a56-tagesstart.md`).
- **AK-6 (Telegram-Disziplin):** `telegram_send.py` unterstützt Projekt- und Session-Angabe. Meldungen gehen nur bei Handlungsbedarf raus, einzeln pro betroffener Session; Format: `[pmTool][A54] Problem: … | Stand: … | Was du tun sollst: … | Datei: <Link>`. Bei Freigaben zeigt der Link direkt auf die Aufgabendatei.
- **AK-7 (Regeln):** `AGENTS.md` und `definitions/AGENTS.md` enthalten byte-identisch die Startprozedur (Master zuerst, Logs auswerten, bereinigen, Startprompts, URL setzen, Telegram nur bei Handlungsbedarf, Berichtskette über den Master).
- **AK-8 (Tests):** Fixture-Bundle für das Skript: Log-Rotation, Bereinigung (tot/beendet/lebend untätig), Link-Bau, Prompt-Ausgabe, URL-Update ohne Datenverlust. Telegram-Format per Mock getestet.
- **AK-9 (Abschluss):** Root-Suite grün, Spiegel erzeugt, Stand committed und gepusht.

# Testfälle (TDD, Vorschlag für den planner)

Testdateien: neu `definitions/tools/tests/test_tagesstart.py`, `definitions/tools/tests/test_telegram_send.py` erweitern.

- **T1:** Bestehendes Session-Log wird nach `logs/<datum>.md` verschoben und das aktuelle Log ist leer; zweiter Start am selben Tag hängt an, statt zu überschreiben.
- **T2:** Registry mit toter, beendeter und lebender untätiger Session → tote/beendete weg, lebende markiert, nichts gekillt.
- **T3:** Eintrag aus früherem Boot (andere Boot-ID) gilt als tot.
- **T4:** Übersicht nennt letzte Aktivität, laufende Arbeiten, wartende Freigaben und ungelesene Nachrichten.
- **T5:** Startprompt für `A56 – Tagesstart` enthält Name, Registrierung, Claim, Gate und Postfach-Pflicht.
- **T6:** `--url` setzt `app_url` in `/content/config.json`, andere Schlüssel bleiben erhalten (Fixture, keine echten Tokens).
- **T7:** Link-Bau mit Unicode/Sonderzeichen: `aufgaben/a56-tagesstart.md` → korrekt urlencodiert.
- **T8:** Telegram-Format enthält Projekt, Session, Problem, Stand, Aktion und Link; ohne Handlungsbedarf wird nichts gesendet.

# Betroffene Dateien (Vorschlag)

- `definitions/tools/tagesstart.py` (neu) und `definitions/tools/tests/test_tagesstart.py` (neu)
- `definitions/tools/telegram_send.py` (+ Tests)
- `definitions/tools/session.py` / `session_abgleich.py` (Startzeit, Bereinigung, falls nötig)
- `AGENTS.md` und `definitions/AGENTS.md` (byte-identisch)
- `README.md`/`definitions/README.md`
- `wissen/features/session-kommunikation.md` (Zugehörige Aufgaben)

# Abhängigkeiten & Kontext

- **A54:** liefert Berichtskette, Statuspflicht, Wache und Push.
- **A55:** liefert lesbare Session-Namen.
- **A45/A46:** Registry und Abgleich.
- Die Tunnel-URL wechselt pro Start; die Startprozedur bekommt sie von der Projektleitung und schreibt sie in `/content/config.json`.

# Feinplanung (TDD)

Leitplanken: Quelle der Wahrheit ist `definitions/tools/`; `tools/` wird am Ende gespiegelt (Drift-Test T7 aus `test_verteilung.py`). Alle neuen Tests liegen unter `definitions/tools/tests/` mit eindeutigem Basisnamen. Keine neuen Abhängigkeiten (nur stdlib + pytest).

## P1 – Tagesstart-Gerüst, App-URL und Detail-Links

- **Ziel:** `tagesstart.py` als CLI (argparse, `main(argv)`), Bundle-Erkennung (`--bundle`, Default über `session.bundle_root()`), `--config` (Default: `config.json` im CWD, produktiv `/content/config.json`). `setze_app_url(pfad, url)` liest die bestehende JSON-Konfiguration, ändert nur `app_url` und schreibt atomar; `detail_link(app_url, relpfad)` baut `<base>/#/detail/<urlencodierter Pfad>` (Pfad relativ zum Bundle).
- **Dateien:** `definitions/tools/tagesstart.py` (neu), `definitions/tools/tests/test_tagesstart.py` (neu).
- **Testfälle:** T6 (`--url` setzt `app_url`, `bot_token`/`chat_id`/fremde Schlüssel bleiben erhalten; abschließender Slash und Leerzeichen werden normalisiert); T7 (`aufgaben/a56-tagesstart.md` → korrekt urlencodiert, Unicode/Sonderzeichen; absoluter Pfad außerhalb des Bundles wird relativiert); `--help` → Exit 0.
- **Abhängigkeiten:** keine.

## P2 – Log-Rotation und getrennte Log-Ströme

- **Ziel:** `rotiere_log(pfad, archiv_verzeichnis, jetzt)`: fehlt die Datei oder ist sie leer, passiert nichts; sonst wird der Inhalt an `wissen/sessions/logs/<datum>.md` angehängt (bestehende Archivdatei desselben Tages wird fortgeschrieben, Trenner nur bei nicht-leerer Datei) und das aktuelle Log geleert. Getrennte Ströme: `logs/<datum>-telegram.md` und `logs/<datum>-tagesstart.md` über einen Helfer `log_zeile(pfad, text)`; das Session-Log bleibt sauber.
- **Dateien:** `definitions/tools/tagesstart.py`, `definitions/tools/tests/test_tagesstart.py`.
- **Testfälle:** T1 (Rotation nach `logs/<datum>.md`, aktuelles Log leer; zweiter Start am selben Tag hängt an statt zu überschreiben; keine doppelten Zeilen); leerer Start rotiert nichts.
- **Abhängigkeiten:** P1.

## P3 – Session-Bereinigung

- **Ziel:** `bereinige_sessions(bundle, jetzt, probe=None, eigene_id=None)`: nutzt `session_abgleich.aufraeumen` (tote/beendete Einträge samt Sperren weg, Boot-ID-Mismatch = tot) und markiert danach lebende, aber untätige Sessions (Heartbeat älter als `UNTATIG_NACH`, z. B. 30 min) als `wartet` mit `wartet_seit`; eigene Session, aktive Sessions und Sessions mit Sperren bleiben unberührt. Lebende Sessions werden nie gekillt.
- **Dateien:** `definitions/tools/tagesstart.py`, `definitions/tools/session.py` (`STATUS_WARTET = "wartet"`), `definitions/tools/tests/test_tagesstart.py`, ggf. `definitions/tools/tests/test_session.py`.
- **Testfälle:** T2 (tote und beendete Einträge weg, lebend-untätige markiert, lebend-aktive unverändert, nichts gekillt); T3 (Eintrag mit anderer Boot-ID gilt als tot, auch wenn die PID zufällig existiert).
- **Abhängigkeiten:** P1.

## P4 – Tagesübersicht

- **Ziel:** `erzeuge_uebersicht(bundle, jetzt)`: letzte Aktivität aus `wissen/log.md` und Session-Log, laufende Arbeiten (Registry + Sperren), abgebrochene/verwaiste Sessions, Aufgaben fertig/offen, wer auf Freigabe wartet (Aufgabe ohne `freigabe: true` bzw. Welle ohne Freigabe), ungelesene Postfächer je Session, `git log -5 --oneline`. Kompakte Textausgabe.
- **Dateien:** `definitions/tools/tagesstart.py`, `definitions/tools/tests/test_tagesstart.py`.
- **Testfälle:** T4 (Fixture-Bundle mit Logs, Registry, Sperre, Postfach und einer Aufgabe, die auf Freigabe wartet → Übersicht nennt letzte Aktivität, laufende Arbeit, wartende Freigabe und ungelesene Nachrichten); leeres Bundle endet ohne Fehler.
- **Abhängigkeiten:** P2, P3.

## P5 – Startprompts

- **Ziel:** `startprompt(name, aufgabe=None, …)` erzeugt einen kopierbaren Prompt: Name nach Schema `<A-NN> – <Kurztitel>` bzw. `Master – Session-Koordination`, Registrierung (`session.py start`), Claim, Freigabe-Gate (Aufgabe UND Welle), Postfach-Pflicht, Berichtsformat an den Master. Ausgabe für den Master und für jede offene Aufgabe ohne lebende Session.
- **Dateien:** `definitions/tools/tagesstart.py`, `definitions/tools/tests/test_tagesstart.py`.
- **Testfälle:** T5 (A56-Prompt enthält Name, Registrierung, Claim, Gate und Postfach-Pflicht); Master-Prompt mit Koordinationsnamen.
- **Abhängigkeiten:** P3, P4.
- **Nachtrag des Masters (2026-12-14):** Jeder Startprompt bekommt eine verbindliche Zeile zum Suchweg —
  Codefragen über den Code-Graphen (`graphify query|def|outline`, nach Änderungen `graphify update .`),
  Wissensfragen über QMD (`python3 tools/qmd_wissen.py suche|frage`), `rg` nur als Fallback — plus die Pflicht,
  im Abschlussbericht eine Zeile `Suchweg: …` zu nennen. Neuer Testfall T5b prüft, dass diese Zeile in Master- und
  Worker-Prompt steht. Grund: die Regeln stehen in `AGENTS.md`, die generierten Prompts nannten sie bisher nicht —
  die Worker griffen deshalb zum `rg`-Fallback.

## P6 – Telegram-Disziplin

- **Ziel:** `telegram_send.py` um strukturierte Meldungen erweitern: `--projekt`, `--session`, `--problem`, `--stand`, `--aktion`, `--datei` (relativ → Link über `app_url` aus der Konfiguration). Format: `[pmTool][A54] Problem: … | Stand: … | Was du tun sollst: … | Datei: <Link>`. Ohne Handlungsbedarf (kein Problem/keine Aktion) wird nichts gesendet (Exit 0, Hinweis). Freier Text bleibt abwärtskompatibel.
- **Dateien:** `definitions/tools/telegram_send.py`, `definitions/tools/tests/test_telegram_send.py`, `definitions/tools/tagesstart.py` (nutzt das Format).
- **Testfälle:** T8 (Format enthält Projekt, Session, Problem, Stand, Aktion und Link; ohne Handlungsbedarf kein API-Aufruf; bestehende Tests bleiben grün).
- **Abhängigkeiten:** P1.

## P7 – Regeln, Doku und Wissen

- **Ziel:** Startprozedur byte-identisch in `AGENTS.md` und `definitions/AGENTS.md` (Master zuerst, Logs auswerten, bereinigen, Startprompts, `--url` setzen, Telegram nur bei Handlungsbedarf, Berichtskette über den Master); `README.md`/`definitions/README.md` um `tagesstart.py`; `wissen/features/session-kommunikation.md` Zugehörige Aufgaben; `wissen/aufgaben/index.md` Stand.
- **Dateien:** `AGENTS.md`, `definitions/AGENTS.md`, `README.md`, `definitions/README.md`, `wissen/features/session-kommunikation.md`, `wissen/aufgaben/index.md`.
- **Testfälle:** `cmp` byte-identisch, `definitions/verify.sh`.
- **Abhängigkeiten:** P1–P6.

## P8 – Abschluss

- **Ziel:** Spiegel `definitions/tools/` → `tools/` erzeugen (Drift-Test T7), Root-Suite `python3 -m pytest` grün, `bash definitions/verify.sh` grün, Doku aktualisiert, Stand committed und gepusht.
- **Dateien:** alle geänderten.
- **Testfälle:** T1–T8, T7-Drift, verify.sh.
- **Abhängigkeiten:** P1–P7.

## Master-Entscheidung zum Commit (2026-12-13 07:21)

- **Kein Sammelcommit.** Nach grünem `definitions/verify.sh` committet A56 nur A56-exklusive Dateien (`definitions/tools/tagesstart.py`, `tools/tagesstart.py`, deren Tests, eindeutig A56-eigene Doku).
- **Gemeinsame Dateien** (`telegram_send.py`, `AGENTS.md`, `README`, `session.py`, Feature-Doku) committet A54 im Koordinations-Commit nach A56/A57; A56 schickt A54 die Änderungsliste.
- Die 33 Root-Suite-Fehler stammen aus A54-in-Arbeit-Tests bzw. bekannten Graphify/Skill-Umgebungsfehlern – nicht aus A56-Dateien.

- 2026-12-13 08:12 (PM): Session `ses_d921a7f32ffeT8TqkoWY7VWNs5` geschlossen (pausiert/idle) – Neustart nach dem A50-Merge gemeinsam mit der Projektleitung.
- 2026-12-13 (Worker `ses_d9108b143ffeZRKBWkGPRf3DtE`, „A56 – Tagesstart“): registriert, Postfach leer, `a56-tagesstart` geclaimt. Tagesstart-Crash reproduziert (`NameError: sys is not defined`, `tools/tagesstart.py:636`); TDD-Fix per coder-Subagent läuft. Statusmeldung an Master (`ses_d91c0b9e7ffe4Npznhs1Vi7nbJ`) per `session.py nachricht` aktuell nicht möglich: Master nicht in Registry registriert („ist nicht registriert“) — Status daher hier dokumentiert, keine Blockade für die Umsetzung.
- 2026-12-13 (Worker, lokaler Abschluss): TDD-Fix (`import sys` + Subprocess-Regressionstest `test_einstieg_help_ohne_nameerror`, Spiegel byte-identisch) per coder umgesetzt, reviewer ohne kritische/wichtige Befunde, fokussierte Tests je Seite 21 passed (`definitions/tools/tests/test_tagesstart.py` und `tools/tests/test_tagesstart.py` einzeln; kombinierter Aufruf nur Doppel-Modulname-Kollision), `--help` Exit 0. `verify.sh`-Baseline (einmalig zu Ende laufend) Schritt 4 rot: `test_neues_projekt.py::test_verify_nach_reset_ist_gruen` — Fixture kopiert nur `telegram_send.py`+Test, `telegram_send.py:162` importiert `tagesstart` (`ModuleNotFoundError`); vorbestehend seit `c5de91e`, unabhängiger vom `sys`-Fix, gemeinsame Datei = A54-Handover, nicht A56-exklusiv beigelegt. Volle Kette (Root-Suite + verify) läuft nur zentral vor dem Push auf kombiniertem Stand A56+A57; Push erst nach Master-Freigabe — lokaler Commit nur A56-exklusiv, Push zurückgehalten. Fertigmeldung (Hash + fokussierte Testergebnisse) an den Master: directer Postfach-Versand per `session.py nachricht` an `ses_d91c0b9e7ffe4Npznhs1Vi7nbJ` wird mangels Registry-Eintrag des Masters abgelehnt („ist nicht registriert“); fertige Meldung daher im Worker-Kanal an den Master übergeben und hier festgehalten. Nachbar-Tests (Nachbar-Regel, 2026-12-13): `definitions/tools/tests/test_telegram_send.py` 42 passed; `tools/tests/test_neues_projekt.py::test_verify_nach_reset_ist_gruen` 1 failed (13 s, inneres `verify.sh` ✗ – reproduziert den Baseline-Befund: Fixture kopiert `tagesstart` nicht mit, `telegram_send.py` importiert es; vorbestehend seit `c5de91e`, keine Fixes in gemeinsamen Dateien, kein Push).

- 2026-12-14 (Worker `ses_d8aeead36ffetDRWYrYck2NE4J`, „A56 – Tagesstart“): **P5-Nachtrag umgesetzt** — `startprompt` trägt für Master- und Worker-Sessions die verbindliche Suchweg-Zeile (Code über `graphify query|def|outline`, nach Änderungen `graphify update .`; Wissen über `python3 tools/qmd_wissen.py suche|frage`; `rg` nur als Fallback) und verlangt `Suchweg: …` im Abschlussbericht. TDD: T5b zuerst rot, dann grün; Schritt 7 im Worker-Prompt an Q2/Q4 angepasst (fokussierte Tests, Gesamtlauf/Push über den Master). **Fokussiert:** `definitions/tools/tests/test_tagesstart.py` 45 passed, `tools/tests/test_tagesstart.py` 45 passed, `test_telegram_send.py` 45 passed, `test_verteilung.py::test_t7_quelle_und_spiegel_sind_inhaltsgleich` 1 passed, `test_neues_projekt.py::test_verify_nach_reset_ist_gruen` 1 passed (Q3 war bereits durch A54 `9772c14` behoben, Fixture kopiert `tagesstart` mit). **P7-Rest nachgezogen:** `wissen/aufgaben/index.md` (A56 „in Umsetzung"), `wissen/features.md` (A56 in Status und Aufgabenliste), `wissen/log.md` (eine Zeile). Spiegel `definitions/tools/tagesstart.py` → `tools/tagesstart.py` und Testdatei byte-identisch. **Offen:** Commit durch fremde Datei-Sperren blockiert (`definitions/tools/tagesstart.py`, `tools/tagesstart.py`, `wissen/aufgaben/index.md`, `wissen/log.md` — Halter A60-Session `ses_d8aebfd7fffesgi1C3DFG539C3`, `pruefe_sperren.py` Exit 4); Freigabe bei A60 angefragt, kein Force, kein Push, zentraler Lauf beim Master.

# Fragen an die Projektleitung

> 2026-12-14 (Session `ses_d8c692a0affeHLxc1WTqHE9Yk1`, „A56 – Referenz“): Referenzstand geprüft
> (`tools/tests/test_tagesstart.py` 44 passed, `--help` Exit 0, `cmp AGENTS.md definitions/AGENTS.md` identisch).
> Die folgenden Entscheidungen liegen beim Master bzw. der Projektleitung.

**Q1 – P7-Rest nachziehen?**
Kontext: `AGENTS.md`/README/Feature-Doku sind erledigt (durch A58 nachgezogen); offen sind `wissen/aufgaben/index.md`
(A56 steht dort noch als „in Planung“) und ein A56-Eintrag in `wissen/features.md`.
Offene Entscheidung: Soll ich diese Statuspflege jetzt nachziehen (nur `wissen/`-Dateien, kein Code)?
Weiter möglich bis zur Antwort: nichts Abhängiges offen; die Arbeit ist vorbereitet.
Default-Annahme: ja, nachziehen, sobald der Master zustimmt — ich ändere bis dahin nichts.

**Q2 – Wann zentraler Lauf (Root-Suite + `definitions/verify.sh`)?**
Kontext: A56 hat lokal gefixte Tests (44 passed je Seite), aber P8 verlangt den grünen Gesamtlauf; parallel laufen
A60 (`tools/tagesplan.py`, 3 Subagenten) und A58. Container hat nur 2 CPUs.
Offene Entscheidung: Jetzt starten oder warten, bis A60 seinen Lauf beendet hat?
Weiter möglich bis zur Antwort: fokussierte Tests, Review, Doku.
Default-Annahme: warten, bis der Master „Lauf frei“ meldet; dann genau ein Gesamtlauf, kein Parallellauf.

**Q3 – Wer behebt den Baseline-Rotpunkt `test_neues_projekt.py::test_verify_nach_reset_ist_gruen`?**
Kontext: Fixture kopiert `tagesstart` nicht mit, `telegram_send.py` importiert es; vorbestehend seit `c5de91e`,
gemeinsame Datei = A54-Handover. Ohne Fix bleibt `verify.sh` rot, egal was A56 macht.
Offene Entscheidung: A54 oder A56?
Weiter möglich bis zur Antwort: nichts (Datei gehört A54).
Default-Annahme: A54 behebt, A56 dokumentiert nur.

**Q4 – Push-Freigabe für den A56-Stand (`07b21ad`)?**
Kontext: Der Commit ist lokal, der Push ist laut `aktuell`-Feld bewusst zurückgehalten.
Offene Entscheidung: Push erst nach grünem zentralen Lauf und ausdrücklicher Master-Freigabe?
Weiter möglich bis zur Antwort: keine Push-Aktion.
Default-Annahme: nicht pushen, bis der Master es ausdrücklich freigibt.

**Q5 – Abschlussstatus von A56?**
Kontext: `task_status: in Umsetzung`; Abnahme ist Menschenrecht.
Offene Entscheidung: Soll A56 nach grünem Lauf auf „zur Abnahme“ gesetzt werden, und wer nimmt ab?
Weiter möglich bis zur Antwort: Status unverändert lassen.
Default-Annahme: erst nach grünem Gesamtlauf und Master-Entscheid umstellen.

## Antworten des Masters (2026-12-14, nach Crash-Recovery)
**Q1 – P7-Rest:** Ja, nachziehen: `wissen/aufgaben/index.md` (A56 nicht mehr „in Planung") und A56-Eintrag in
`wissen/features.md`. Reihenfolge: erst nach dem A53-Abschluss, weil A53 `features.md` hält; `log.md` hält A60 —
A56 schreibt dort nur eine Zeile, nachdem A60 den Plan-Commit gemacht hat.
**Q2 – Zentraler Lauf:** Der Master fährt genau einen Gesamtlauf (Root-Suite + `definitions/verify.sh`) zentral —
er lief am 14.12. auf `976987c`. A56 macht nur fokussierte Tests, danach „Lauf frei" melden.
**Q3 – Baseline-Rotpunkt:** A56 behebt ihn (A54 ist abgeschlossen, `definitions/tools/tests/test_neues_projekt.py`
ist frei). Test-first: `tagesstart` in die Fixture-Kopie aufnehmen, roter Fall zuerst.
**Q4 – Push:** Kein Push durch Worker-Sessions. Der Master pusht nach grünem Lauf und ausdrücklichem Auftrag der
Projektleitung; lokal committen ist erlaubt und erwünscht.
**Q5 – Abschluss:** Nach grünem Gesamtlauf setzt der Master `task_status: zur Abnahme`; die Abnahme erteilt die
Projektleitung. Bis dahin bleibt der Status `in Umsetzung`.

# Ergebnisse
- 2026-12-15 (Projektleitung, Chat): **abgenommen.** A56 auf `abgeschlossen` gesetzt, Live-Status geleert; Umsetzung und Nachweise siehe oben (Lauf 4: 2590 passed, `verify.sh` Exit 0).
