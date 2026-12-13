---
type: Task
title: "A56: Tagesstart, Session-Bereinigung und Benachrichtigungs-Disziplin"
description: Beim Tagesstart zuerst die Master-Session aufrufen lassen: Logs auswerten, Session-Liste bereinigen, Startprompts ausgeben, App-URL zentral setzen und Telegram-Meldungen auf echte Handlungsbedarfe mit direktem Datei-Link beschränken.
task_status: offen
phase: 2 Planung
priority: hoch
assigned_to: planner
feature: /features/session-kommunikation.md
welle: wellen/w3.md
owner: ai
aktuell: ""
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
