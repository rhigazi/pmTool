---
type: Feature
title: Session-Kommunikation & Koordination
description: Mehrere parallele Arbeitssessions (bis 10 im selben Container) teilen Status, sperren Aufgaben und Dateien, tauschen Nachrichten aus und übergeben Arbeit sauber.
tags: [features, sessions, koordination, locking]
status: in Umsetzung
priority: hoch
---

# Ziel

Bis zu zehn Sessions können gleichzeitig im selben Colab-Container bzw. Rechner-Verzeichnis laufen. Sie sollen sich gegenseitig **nicht** die Arbeit kaputt machen: eine gemeinsame Registry zeigt, wer läuft; Aufgaben und heiße Dateien werden vorübergehend gesperrt; Nachrichten und Übergaben verbinden Sessions; ein Reiter in der App macht alles sichtbar. Oberste Regel: **Keine Sperre bleibt stehen, wenn es die Session nicht mehr gibt.**

# Umsetzung (geplant)

- **Registry & Heartbeat:** `wissen/sessions/s<id>.json` je Arbeitssession (JSON, kein OKF-Scan), Unter-Agenten als Kinder, Historie in `wissen/sessions/log.md` (getrackt).
- **Lebendigkeit:** PID + Prozess-Startzeit + Container-Boot-ID; Heartbeat nur weiches Signal. Start-Abgleich, Abgleich vor jedem Claim, periodisch im Server.
- **Sperren:** `wissen/aufgaben/.sperren/<aufgabe>.lock` per `O_EXCL`, Halter = Arbeitssession, Unter-Agenten verliehen, Lease + Datei-Überschneidungsprüfung.
- **Postfach & Übergabe:** JSON-Nachrichten je Session, gelesen bei Rundenwechsel; validierter `# Übergabe`-Abschnitt in der Aufgabe.
- **App-Reiter „Sessions":** Liste mit Status und Sperren; Lösch-Markierung ist ein Menschen-Kanal (mit Bestätigung, wenn die Session noch lebt).
- **Durchsetzung:** API-Prüfung für Session-Aufrufer, verbindliche Regeln in `AGENTS.md`/`definitions/AGENTS.md`, Aufräumen in `start.sh`.
- **Datei-Sperren & Commit-Barriere (A51, Ausbaustufe):** Feingranulare Sperren je gemeinsam genutzter Datei (Halter, Aufgabe, Lease); Kopplung an den Aufgaben-Claim (atomar, alles oder nichts) inkl. Freigabe beim Release; Aufräumen toter Datei-Sperren über den Abgleich; `pre-commit`-Barriere gegen Änderungen an fremd gesperrten Dateien; Notfall-Ausnahme `--force` nur über den Menschen-Kanal mit Vermerk. Umsetzung erst nach dem A50-Merge (Entscheidung der Projektleitung 2026-12-13).

# Akzeptanzkriterien

- Nach einem Neustart wird zuerst der reale Session-Bestand ermittelt; tote Sessions halten keine Sperren mehr.
- Ein zweiter Agent kann dieselbe Aufgabe nicht gleichzeitig bearbeiten (atomare Sperre, Exit 3).
- Kollidierende Dateien zwischen Aufgaben werden vor dem Claim erkannt.
- Die Projektleitung sieht alle Sessions im eigenen Reiter und kann falsche Einträge zum Löschen markieren.
- Ein Unter-Agent kann die Sperre seiner Arbeitssession nicht verwaisen lassen.
- Bestehende OKF-Ansichten und der Bundle-Scan bleiben unverändert (Laufzeitdateien sind kein `.md`).
- Ein Commit, der fremd gesperrte Dateien ändert, wird blockiert; `--force` ist nur über den Menschen-Kanal mit Vermerk möglich (A51).

# Zugehörige Aufgaben

- [A45: Session-Registry und Heartbeat](/aufgaben/a45-session-registry.md)
- [A46: Lebendigkeitsprüfung und Start-Abgleich](/aufgaben/a46-session-abgleich.md)
- [A47: Aufgaben-Claim und Release](/aufgaben/a47-aufgaben-claim.md)
- [A48: Session-Postfach und Übergabe](/aufgaben/a48-session-postfach.md)
- [A49: App-Reiter Sessions mit Lösch-Markierung](/aufgaben/a49-sessions-reiter.md)
- [A50: Sperr-Durchsetzung und Session-Regeln](/aufgaben/a50-sperr-durchsetzung.md)
- [A51: Datei-Locks und harte Durchsetzung (Ausbaustufe)](/aufgaben/a51-datei-locks.md)
- [A52: Session-Laufzeitdateien in Zielprojekten ignorieren](/aufgaben/a52-session-ignore-verteilung.md)
- [A54: Master-Worker-Protokoll](/aufgaben/a54-master-worker-protokoll.md)
- [A55: Lesbare Session-Namen](/aufgaben/a55-session-namen.md)
- [A56: Tagesstart, Session-Bereinigung und Benachrichtigungs-Disziplin](/aufgaben/a56-tagesstart.md)
- [A57: Fragen-Kanal – Fragen in der Aufgabe stellen und per Telegram verlinken](/aufgaben/a57-fragen-kanal.md)
- [A58: Log-Archivierung – alle drei Logs rotieren statt unbegrenzt wachsen lassen](/aufgaben/a58-log-archivierung.md)
