---
type: Feature
title: Session-Kommunikation & Koordination
description: Mehrere parallele Arbeitssessions (bis 10 im selben Container) teilen Status, sperren Aufgaben und Dateien, tauschen Nachrichten aus und übergeben Arbeit sauber.
tags: [features, sessions, koordination, locking]
status: umgesetzt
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

# Log-Archivierung (A58, Stand 2026-12-14)

- **Drei Logs:** Session-Log `wissen/sessions/log.md`, Projekt-Log `wissen/log.md`, Entscheidungslog `wissen/entscheidungen/log.md`; alle drei werden vom Tagesstart (`tools/tagesstart.py`, Kern in `tools/log_rotation.py`) im Rahmen gehalten.
- **Rotation:** Das Session-Log wandert bei jedem Tagesstart nach `wissen/sessions/logs/<datum>.md` und wird mit Standardkopf neu angelegt (höchstens ein Tag aktiv; `--keine-rotation` überspringt das).
- **Split ≠ Archivieren:** Wissens-Logs warnen ab 250 KiB je Datei und werden ab 300 KiB mechanisch in aktive Teile (`log-2.md`, `log-3.md` …) gesplittet — ohne Stichtag und ohne Wellenabschluss; alle Teile bleiben aktiv, byte-identisch übernommen (A38-Anker bleiben).
- **Archiv:** Nur mit `--rotieren-bis <YYYY-MM-DD>` durch den Master nach bestätigtem Wellenabschluss. Ohne Flag bleibt es beim Trockenlauf-Bericht: Konjunktiv („würden migriert"), Vorschau-Stichtag = letzter Tag des Vormonats, Zieldateien „(geplant)", es wird nichts geschrieben. Einträge bis zum Stichtag wandern nach Eintragsmonat in `archiv/log-<YYYY-MM>.md` (`-2.md` …), vorhandene Archive werden fortgeschrieben; atomar (Temp + `os.replace`), Zählprobe (Multiset) vor dem Schreiben, idempotent, Fehler → Exit 1, ungültiger Stichtag → Exit 2.
- **QMD-only-Leseregel:** Wissens-Logs und Archive werden nur über QMD gelesen (`suche`/`frage`, dann `hole`/`mehr`), nie vollständig im Modellkontext; `rg` nur als Notfall bei fehlendem oder veraltetem Index. Nach tatsächlichem Schreiben ruft der Tagesstart einmal je Lauf `qmd_wissen.py update` auf (best effort, Timeout 60 s); `--kein-index` schaltet das ab, bei Fehlschlag steht „Index nicht aktualisiert – Master muss nachholen" im Bericht.
- **Entscheidungslog-Schema:** `tools/log_schema.py` prüft Überschrift `## YYYY-MM-DD: <Kernsatz>` und die Pflichtfelder `Aufgabe` (Link oder `keine Aufgabe (Projektleitung)`), `Kontext`, `Entscheidung`, `Begründung`, `Auswirkung`; Revision statt Umschreiben — der neue Eintrag verweist zurück (`Ersetzt:`), der alte bleibt und endet mit genau einer `Ersetzt durch:`-Zeile.
- **App:** `overview.details` liefert `fortsetzung` und `archiv`; die Entscheidungen- und Projekt-Ansicht zeigen aktive Teile normal und je Archivmonat eine eingeklappte Gruppe (Link inkl. Anker auf die Archivdatei).
- **Stand (2026-12-14):** P1–P11 umgesetzt und lokal committet; der P12-Trockenlauf liegt als Bericht vor (Stichtag `2026-11-30`: 3 von 5 Projekt-Log- und 53 von 78 Entscheidungs-Einträgen würden in Monatsarchive wandern, Zählprobe je Datei ok, kein Split). Die Ausführung auf den echten Logs bleibt an Berichtssichtung und bestätigten Wellenabschluss gebunden (AK-9); P13-Vorbereitung: Spiegel `definitions/tools/` → `tools/` byte-identisch (T7 grün), Root-Suite und `definitions/verify.sh` laufen zentral beim Master.
- **`hole --eintrag`:** `python3 tools/qmd_wissen.py hole <dokument> --eintrag <anker>` gibt genau einen Abschnitt aus (A38-Anker, `--json` kompatibel).

# Tagesplan (A60, Stand 2026-12-14)

- **Eine Quelle:** Der Master führt den Tagesablauf in der rolling Datei `wissen/sessions/tagesplan.md` mit OKF-Frontmatter (`type: Tagesplan`, `stand`) und Tagesschnitten `## YYYY-MM-DD` (neuester oben). Der Plan nennt je Schritt Nummer, Bezeichnung, Aufgabenlink, Rolle/Session, Abhängigkeiten, Parallelität, Gate, Status und Notiz; Details und Paketpläne stehen ausschließlich in der verlinkten [A60-Aufgabe](/aufgaben/a60-tagesplan-master.md) (AK-10: Verweis statt Kopie).
- **Prüfen und steuern:** `python3 tools/tagesplan.py pruefen` validiert Datei, Frontmatter, Nummernkreis, Aufgabenverweise, Abhängigkeiten/Zyklen und Gates (Exit 0/1; `--tag YYYY-MM-DD`, `--json`, `--bundle`). `python3 tools/tagesplan.py naechster` liefert den ersten `offen`- oder `blockiert`-Schritt samt `blockiert durch` (Exit 0/1, Aufruffehler 2). Unbekannte `##`-Überschriften und unmögliche Daten werden als Warnung gemeldet; Default-Tag ist `max(tage)`.
- **Tagesstart und App:** `tagesstart.py --uebersicht` zeigt den Tagesplan-Kopf (Stand, Anzahl Schritte, Nächster, Parallel, Blockiert) nach „Letzte Session-Aktivität“, warnt bei fehlendem oder veraltetem Plan und meldet Befunde bei kaputtem Plan; `--prompts` nimmt einen Tagesplan-Abschnitt in den Master-Prompt auf. Die App zeigt in der Übersicht einen kompakten, lesenden Block „Tagesplan“ mit Dateilink (A60/P5), ohne neuen Reiter oder Endpunkt.
- **Pflege:** Nur der Master schreibt den Tagesplan; Worker führen weiterhin nur `aktuell` in ihrer Aufgabe.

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
- [A60: Tagesplan des Masters – Aufgaben, Abhängigkeiten, Reihenfolge und Parallelität an einer Stelle](/aufgaben/a60-tagesplan-master.md)

# Abschluss (2026-12-15)
- Die Projektleitung hat A51, A53, A56, A58 und A60 am 2026-12-15 abgenommen; Welle 3 ist geschlossen. Lauf 4: 2590 passed, `verify.sh` Exit 0.
- **Tagesplan-Diagramm (A61, 2026-12-15):** Die App zeigt die Abhängigkeiten und Reihenfolge des Tagesplans als SVG-Diagramm in der Übersicht (Knoten je Schritt, Pfeile für `abhängig von`, gestrichelte Linien für `parallel mit`, nächster Schritt hervorgehoben).
