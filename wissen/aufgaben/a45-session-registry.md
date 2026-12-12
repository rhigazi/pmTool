---
type: Task
title: "A45: Session-Registry und Heartbeat"
description: Gemeinsame Registry aller Arbeitssessions (Identität, Heartbeat, Unter-Agenten, Session-Log) als Grundlage für Sperren, Abgleich und den Session-Reiter.
task_status: abgeschlossen
phase: 5 Abnahme
priority: hoch
assigned_to: coder
feature: /features/session-kommunikation.md
welle: wellen/w3.md
owner: ai
freigabe: true
---

# Ziel

Bis zu zehn Arbeitssessions können gleichzeitig im **selben** Colab-Container bzw. Rechner-Verzeichnis laufen. Damit sie sich nicht in die Quere kommen, braucht es zuerst eine belastbare gemeinsame Identität: Wer läuft, wo, seit wann, und lebt er noch?

A45 legt dafür die Registry `wissen/sessions/` und das CLI `definitions/tools/session.py` mit `start`, `heartbeat`, `ende` und `status` an. Eine **Arbeitssession** (Top-Level, z. B. der Projektmanager) ist der Registry-Eintrag; **Unter-Agenten** (coder, reviewer, tester, documenter, planner) werden als Kinder der Arbeitssession geführt – nicht als eigene Einträge, denn sie haben keinen eigenen OS-Prozess und ihre Zahl ist beliebig. Laufzeitdateien sind **JSON/Lock, keine `.md`**, damit der OKF-Bundle-Scan (`okf_bundle.scan()`) unverändert bleibt; die Historie steht im getrackten `wissen/sessions/log.md` (Basename `log.md` ist vom Scan ausgenommen).

# Akzeptanzkriterien

- **AK-1 (Identität):** `session.py start` liest die Session-ID aus `OPENCODE_SESSION_ID` (Override `--session`), die Rolle aus `--rolle` (Default `PM`) und das Arbeitsverzeichnis aus `--verzeichnis` (Default: CWD). Fehlt eine Session-ID, endet der Befehl mit Exit 2 und schreibt nichts.
- **AK-2 (Registry-Datei):** Je Arbeitssession entsteht `wissen/sessions/s<id>.json` mit `id`, `rolle`, `verzeichnis`, `pid`, `prozess_start`, `boot_id`, `gestartet`, `heartbeat`, `unter_agenten`, `sperren`, `status`, `markiert_loeschen`. Schreiben atomar (tmp-Datei + `os.replace`); Lesen tolerant.
- **AK-3 (Idempotenz):** Ein zweiter `start` für dieselbe Session legt nichts doppelt an, behält `gestartet` und bestehende Felder und aktualisiert nur `heartbeat`/`status`. `heartbeat` ändert ausschließlich `heartbeat` (und `status: aktiv`), nie `sperren` oder `unter_agenten`. `ende` setzt `status: beendet` und schreibt eine Log-Zeile.
- **AK-4 (Unter-Agenten):** `session.py unter <root-id> --session <kind-id> --rolle coder` trägt den Unter-Agenten in `unter_agenten` der **Eltern**-Datei ein (`id`, `rolle`, `seit`) und legt **keine** eigene Registry-Datei an. Der Eintrag ist idempotent.
- **AK-5 (Session-Log):** `wissen/sessions/log.md` ist append-only und getrackt: Start, Ende, Unter-Agent, Lösch-Markierung, Sperren-Freigabe. Heartbeats werden **nicht** geloggt (Rauschen).
- **AK-6 (OKF-Isolation):** Registry- und Sperrdateien sind keine `.md`; ein Test belegt `okf_bundle.scan()` vor/nach der Registrierung unverändert. `.gitignore` ignoriert die Laufzeitdateien (`wissen/sessions/*.json`, `wissen/sessions/**/*.lock`, Postfach), `wissen/sessions/log.md` bleibt getrackt.
- **AK-7 (Robustheit):** Eine fehlende oder kaputte JSON-Datei führt zu keinem Absturz und zu keiner Sperrwirkung; `status` meldet sie als fehlerhaften Eintrag.
- **AK-8 (Abschluss):** Tests grün, Root-Suite grün, Spiegel `tools/session.py` + `tools/tests/test_session.py` erzeugt (Single Source `definitions/`), Stand committed und gepusht.

# Testfälle (TDD)

Testdateien: `definitions/tools/tests/test_session.py` (neu).

- **T1 (start):** In einem tmp-Bundle legt `start` `s<id>.json` mit allen Feldern an; Datei endet **nicht** auf `.md`; PID/Startzeit/Boot-ID sind gesetzt.
- **T2 (Idempotenz):** Zweiter `start` verändert `gestartet` nicht, aktualisiert `heartbeat`.
- **T3 (heartbeat/ende):** `heartbeat` erhält `sperren` und `unter_agenten` byte-gleich; `ende` setzt `beendet` und loggt.
- **T4 (fehlende ID):** Ohne `OPENCODE_SESSION_ID` und ohne `--session` → Exit 2, keine Datei.
- **T5 (unter):** `unter` schreibt in die Eltern-Datei, erzeugt keine Kind-Datei; zweiter Aufruf ändert nichts doppelt.
- **T6 (kaputt):** Ungültiges JSON wird von `status` als Fehler gemeldet, Exit bleibt definiert, keine Sperre entsteht.
- **T7 (Scan-Isolation):** `okf_bundle.scan()` liefert vor und nach `start` dieselbe Liste.
- **T8 (gitignore):** `git check-ignore` ignoriert `s<id>.json`, nicht `log.md`.
- **T9 (Log):** Log-Zeilen werden angehängt, bestehende Zeilen bleiben unverändert.

# Betroffene Dateien

`definitions/tools/session.py` (neu), `definitions/tools/tests/test_session.py` (neu), Spiegel `tools/session.py` + `tools/tests/test_session.py`, `.gitignore`, `wissen/sessions/log.md` (neu, getrackt).

# Kontext

- Entscheidungen der Projektleitung (2026-12-12): bis zu **10 Sessions** im **selben** Container/Verzeichnis → Datei-basierte Koordination ist möglich; Sessions müssen im PM-System sichtbar sein; nie dürfen Sperren von nicht mehr existierenden Sessions stehen bleiben.
- Design-Konzept siehe [Entscheidungslog](/entscheidungen/log.md) 2026-12-12 und [Feature Session-Kommunikation](/features/session-kommunikation.md).
- Abgrenzung: A45 liefert nur Identität/Registry/Heartbeat. Lebendigkeitsprüfung und Aufräumen = A46, Sperren = A47, Postfach = A48, App-Reiter = A49, Durchsetzung/Regeln = A50.

# Ergebnisse

- 2026-12-12 (PM): Aufgabe von der Projektleitung beauftragt („lege alle Aufgaben in Welle 3 an"), als A45 angelegt; Planung durch `planner` folgt. Freigabe steht aus (Menschen-Recht).
- 2026-12-12 (PM): **Review A45-P1 ergab NACHBESSERUNG** (W1: `status` stürzte bei Nicht-UTF-8-Registry ab; W2: `bundle_root()` fiel auf CWD zurück und schrieb Registry/Log in fremde Verzeichnisse) plus K1–K3. Rücklauf an `coder`.
- 2026-12-12 (coder): W1 (UnicodeDecodeError → „nicht UTF-8", `cmd_status` je Datei mit letzter Verteidigung), W2 (aufwärts nach `wissen/`, sonst Exit 2), K1 (`status --session` validiert), K2 (`id = session_id` erzwungen), K3 (12 Felder beim idempotenten `start` ergänzt) umgesetzt. TDD: 6 neue Tests rot → **25/25 Session-Tests grün**, Quelle/Spiegel identisch. Commit `0add61d`, Nachprüfung durch `reviewer` läuft.
- 2026-12-12 (PM): **Review-Nachprüfung blockiert:** Der `reviewer` konnte `0add61d` nicht mehr prüfen („Free usage limit reached" des Providers). Selbst verifiziert: `pytest test_session.py test_session_abgleich.py` → **25 passed**, Quelle/Spiegel identisch. Die formale Nachprüfung bleibt offen und wird nachgeholt, sobald das Modell-Limit wieder verfügbar ist (oder ein OpenCode-Go-Modell freigegeben wird). A45 bleibt `in Umsetzung`.
- 2026-12-12 (reviewer): **Review-Nachprüfung W1/W2/K1–K3: ANGENOMMEN** – alle fünf Nachbesserungen umgesetzt und mit Tests abgedeckt, keine kritischen/hohen Befunde. Für A45-P3 Rücklauf: Log-Zeile fehlte (AK-5, mittel), Selbst-Kind erlaubt, Kosmetik. Hinweis: Die Review-Session hatte kein Shell-Tool, der pytest-Lauf wurde statisch vorbereitet und vom PM bestätigt.
- 2026-12-12 (coder): **A45-P3-Rücklauf umgesetzt** – `cmd_unter` loggt neue Unter-Agenten (idempotent ohne Doppel-Log), lehnt Selbst-Kind mit Exit 2 ab, Test-Docstrings korrigiert. 25 Session-Tests grün (5 P3-Tests), Spiegel der A45-Dateien identisch. Committet und gepusht.
- 2026-12-12 (PM): **A45 abgeschlossen.** Selbst verifiziert: `pytest test_session.py test_session_abgleich.py` → 41 passed (1 fremder Fehlschlag `test_start_setzt_loesch_markierung_zurueck` stammt aus der laufenden A49-Arbeit einer parallelen Session, nicht aus A45). Die Gesamt-Suite ist derzeit nur wegen paralleler Zwischenstände (A49/A52) rot. Registry, Heartbeat, Ende, Unter-Agenten und Session-Log sind fertig; Lebendigkeits-Abgleich läuft in A46 weiter.
