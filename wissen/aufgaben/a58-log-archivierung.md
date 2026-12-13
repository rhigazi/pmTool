---
type: Task
title: "A58: Log-Archivierung – alle drei Logs rotieren statt unbegrenzt wachsen lassen"
description: "Alle drei Logs bleiben schlank, ohne dass etwas verloren geht: Das Session-Log rotiert schon täglich beim Tagesstart (A56); Projekt-Log und Entscheidungslog werden bei Wellenabschluss monatsweise in Archivdateien überführt und bleiben in der App sichtbar."
task_status: offen
phase: 2 Planung
priority: normal
assigned_to: planner
feature: /features/session-kommunikation.md
owner: ai
aktuell: "PM: A58 an Master übergeben (Postfach-Auftrag 2026-12-13), wartet auf Planung nach A56-Abschluss"
freigabe: false
---

# Ziel

Kein Log wächst unbegrenzt, und nichts geht verloren. Die aktiven Dateien bleiben so schlank, dass der Session-Start nicht mehr die ganze Historie lesen muss — die archivierten Einträge bleiben über Archivdateien, App und QMD-Suche erreichbar. Rotiert wird **bei inhaltlichem Abschluss** (Wellen- oder Phasenende), ausgeführt beim darauf folgenden Tagesstart — nicht kalendarisch irgendwann und nicht mitten in einer laufenden Welle.

# Vorschlag der Fragen-Session (2026-12-13)

Die drei Logs werden unterschiedlich behandelt, weil sie unterschiedliche Zwecke haben:

| Log-Datei | Bestand bei Anlage (2026-12-13) | Behandlung |
|---|---|---|
| `wissen/sessions/log.md` | ca. 8 KB, Append-only-Zeilen (Start/Ende/Sperren) | **Unverändert lassen:** Die Rotation existiert bereits (A56): Beim Tagesstart wird die ganze Datei nach `wissen/sessions/logs/<datum>.md` archiviert und geleert (`tools/tagesstart.py`, `rotiere_log`). A58 fasst diese Rotation nicht an, sie läuft nur künftig auch für die anderen Logs zur gleichen Startprozedur. |
| `wissen/log.md` (Update-Log) | ca. 96 KB, 5 Datumsabschnitte (14.11.–13.12.2026) | Abschnitte **abgeschlossener Monate** in `wissen/archiv/log-<YYYY-MM>.md` überführen. Überschriften haben nur ein Datum (`## YYYY-MM-DD`). |
| `wissen/entscheidungen/log.md` | ca. 74 KB, 70 Einträge (53 im November, 17 im Dezember) | Abschnitte **abgeschlossener Monate** in `wissen/entscheidungen/archiv/log-<YYYY-MM>.md` überführen. Überschriften: `## YYYY-MM-DD: Titel`. Diese Datei wächst am schnellsten und wird als erstes rotiert. |

Verbindliche Regeln aus diesem Vorschlag:

- **Rotieren statt leeren oder löschen.** Die aktive Datei behält ihren Kopf (Titel + Formatkommentar) und einen Hinweis auf die Archivdateien; Einträge wandern vollständig ins Archiv.
- **Auslöser ist der Wellen-/Phasenabschluss**, den die Projektleitung bzw. der Master bestätigt — nicht der Monatswechsel allein. Der laufende Monat bleibt immer aktiv, damit keine Welle mitten in der Arbeit zerschnitten wird.
- **Ausführung nur beim Tagesstart** (Master-Session), gleicher Ablauf wie beim Session-Log. Der Tagesstart **zeigt Rotationskandidaten an**, sobald eine Schwelle erreicht ist (Richtwerte, vom `planner` zu bestätigen: mehr als 100 Entscheidungseinträge oder eine aktive Log-Datei über 120 KB), führt die Rotation aber nur nach bestätigtem Wellenabschluss aus.
- **Kein Verlust, keine Duplikate:** Vorher/nachher zählt eine Probe die Einträge (aktiv + Archiv = vorheriger Bestand). Ein zweiter Lauf am selben Tag ist ein No-op; ein bereits vorhandenes Archiv desselben Monats wird fortgeschrieben, nicht überschrieben. Schreiben erfolgt atomar (Temp-Datei + Ersetzen); bei einem Fehler bleibt die aktive Datei unverändert.
- **App bleibt vollständig:** Entscheidungen-Liste und Projekt-Ansicht zeigen aktive **und** archivierte Einträge (neueste zuerst). Die Links zeigen auf die tatsächliche Datei (inkl. Archivpfad) und nutzen die bestehenden Anker aus A38. Bestehende externe Lesezeichen auf den alten Pfad können brechen — dokumentierte, akzeptierte Folge; ein Redirect ist in dieser Aufgabe nicht vorgesehen (der `planner` prüft nur, ob er klein mitbaubar ist).
- **Erster Produktivlauf ist getrennt freizugeben:** Die Umsetzung testet ausschließlich auf Fixture-/Test-Bundles. Das Rotieren der echten Bestands-Logs ist ein eigener Schritt nach dem Abschluss der laufenden Welle und braucht eine gesonderte Freigabe der Projektleitung — vorher liefert der Tagesstart nur einen Bericht (Dry-Run: „diese Einträge würden rotiert“), ohne zu schreiben.
- Nach jeder Rotation wird der QMD-Index aktualisiert, damit die Suche umgehend die Archivdateien findet.

# Akzeptanzkriterien

- **AK-1 (Drei Logs, drei Behandlungen):** Session-Log-Rotation bleibt unverändert die Tagesrotation aus A56; Projekt-Log und Entscheidungslog werden monatsweise rotiert. Keine vierte Logik, kein Löschen.
- **AK-2 (Auslöser Wellenabschluss):** Rotiert werden nur Abschnitte aus Monaten, die vor dem laufenden Monat liegen **und** zu einer abgeschlossenen Welle/Phase gehören. Der laufende Monat bleibt immer vollständig aktiv.
- **AK-3 (Ausführung Tagesstart):** Die Rotation läuft in der Startprozedur (`tools/tagesstart.py`) und wird im Tagesstart-Bericht mit Dateinamen und Eintragszahlen gemeldet. Ohne Wellenabschluss kein Schreiben — auch nicht bei erreichter Schwelle.
- **AK-4 (Kandidaten-Anzeige):** Der Tagesstart meldet einen Rotationskandidaten, sobald die Schwelle erreicht ist (Richtwerte: > 100 Entscheidungseinträge oder > 120 KB in einer aktiven Log-Datei; `planner` bestätigt die Werte in der Planung).
- **AK-5 (Kein Verlust):** Die Zahl der Einträge ist vor und nach der Rotation identisch (aktive Datei + Archivdateien). Archivdatei desselben Monats wird fortgeschrieben; zweiter Lauf ohne neue abgeschlossene Monate ändert nichts.
- **AK-6 (Atomar und sicher):** Schreiben über Temp-Datei + Ersetzen; schlägt das Schreiben fehl, bleibt die aktive Datei unverändert und der Lauf meldet den Fehler statt still zu scheitern.
- **AK-7 (App-Vollständigkeit):** Entscheidungen-Liste und Projekt-Ansicht zeigen aktive und archivierte Einträge gemischt, neueste zuerst; jeder Eintrag verlinkt mit A38-Anker auf seine tatsächliche Datei (Archivpfad korrekt kodiert). Ohne Archivdateien bleibt das Verhalten wie heute.
- **AK-8 (Suche):** Nach der Rotation findet die QMD-Suche die Einträge in den Archivdateien (Index wurde aktualisiert); die Projektleitung kann das gegenprüfen.
- **AK-9 (Erstlauf-Schutz):** Die reale Rotation der Bestands-Logs erfolgt nicht durch die Umsetzung selbst, sondern erst nach gesonderter Freigabe und mit vorherigem Dry-Run-Bericht. Bis dahin schreibt der Mechanismus nur in Test-Bundles.
- **AK-10 (Regeln und Abschluss):** Die Rotationsregel steht byte-identisch in beiden `AGENTS.md`; Kopfkommentare der beiden aktiven Logs verweisen auf die Archivdateien; Doku (README, Vorlage für neue Projekte) ist nachgezogen; Root-Suite grün, Spiegel erzeugt, Stand committed und gepusht.

# Testfälle (TDD, Vorschlag für den planner)

Testdateien: neu `definitions/tools/tests/test_log_rotation.py` (oder in `test_tagesstart.py`, nach dem Dafürhalten des `planner`), ergänzend `definitions/app/tests/test_projekt.py` bzw. `test_log_anker.py` für die App-Ansicht.

- **T1 (Monatsrotation Entscheidungen):** Fixture mit November- und Dezember-Abschnitten, Dezember ist laufender Monat → November landet in `entscheidungen/archiv/log-2026-11.md`, Dezember bleibt aktiv, Eintragszahl vorher = nachher.
- **T2 (Monatsrotation Projekt-Log):** Überschriften nur mit Datum (`## YYYY-MM-DD`) → gleiche Rotation nach `wissen/archiv/log-<YYYY-MM>.md`.
- **T3 (Session-Log unverändert):** Bestehende A56-Tests zur Tagesrotation (`test_tagesstart.py`, T1) laufen unverändert grün — A58 bricht die Session-Log-Rotation nicht.
- **T4 (No-op-Fälle):** Kein abgeschlossener Monat, leere Datei, fehlende Datei → nichts wird geschrieben, kein Fehler.
- **T5 (Idempotenz):** Zweiter Lauf ohne neue abgeschlossene Monate verändert weder aktive Datei noch Archiv (keine Duplikate); findet er einen neuen Monat, hängt er an die passende Monatsdatei an.
- **T6 (App-Ansicht):** Gemischte Liste aktiv + Archiv, neueste zuerst; Link kodiert den Archivpfad korrekt und springt per Anker zum Eintrag (A38-Verhalten bleibt erhalten).
- **T7 (Tagesstart-Bericht):** Schwelle erreicht, Welle offen → Kandidat wird gemeldet, nichts rotiert. Welle abgeschlossen → Rotation läuft und wird mit Dateinamen und Zahlen berichtet. Dry-Run schreibt nichts.
- **T8 (Fehlersicherheit):** Simulierter Schreibfehler → aktive Datei byte-identisch wie vorher, Fehler wird gemeldet.

# Betroffene Dateien (Vorschlag)

- `definitions/tools/tagesstart.py` (und Spiegel `tools/tagesstart.py`) — Kandidaten-Anzeige und Rotationsaufruf in der Startprozedur; bei Bedarf ein eigenes Modul `definitions/tools/log_rotation.py` (Quelle ist immer `definitions/`, `tools/` ist nur der Spiegel)
- `definitions/tools/tests/test_log_rotation.py` (neu) bzw. `definitions/tools/tests/test_tagesstart.py` (ergänzend)
- `definitions/app/static/js/projekt.js` (Entscheidungen-Liste und Projekt-Log über aktive + Archivdateien lesen), ggf. `definitions/app/static/js/detail.js`; Tests `definitions/app/tests/test_projekt.py`, `test_log_anker.py`
- `AGENTS.md` und `definitions/AGENTS.md` (Rotationsregel, byte-identisch)
- `wissen/log.md` und `wissen/entscheidungen/log.md` (Kopfkommentar mit Archiv-Hinweis; eigentliche Rotation der Bestände erst nach gesonderter Freigabe, AK-9)
- `definitions/wissen-vorlage/` (Kopfkommentare der Vorlage-Logs; Archiv-Konvention für neue Projekte)
- `README.md` / `definitions/README.md`, `wissen/features/session-kommunikation.md` (Zugehörige Aufgaben), `wissen/aufgaben/index.md`
- Eintrag im Entscheidungslog bei der Freigabe/Umsetzung (Entscheidung: Auslöser Wellenabschluss, Ausführung Tagesstart)

# Abhängigkeiten & Kontext

- **A56 (Tagesstart, Log-Rotation Session-Log)** muss abgeschlossen sein, bevor A58 umgesetzt wird — beide arbeiten in `tagesstart.py`, also **seriell, nicht parallel**. A58 baut auf `rotiere_log` auf bzw. ergänzt die Startprozedur um die beiden Wissens-Logs.
- **A38 (Log-Anker)** liefert die stabilen Anker und die Sprunglogik, auf denen AK-7 aufbaut; Anker werden aus Überschriften erzeugt, deshalb dürfen Überschriften beim Rotieren **nicht** verändert werden.
- **A57 (Fragen-Kanal)** ist keine Abhängigkeit, aber der Anlass dieser Aufgabe kam aus der Fragen-Session; die hier dokumentierten Default-Annahmen stehen bewusst im Vorschlag, damit die Planung nicht blockiert ist.
- Bestandszahlen bei der Anlagenprüfung (2026-12-13): `wissen/log.md` ca. 96 KB / 5 Abschnitte, `wissen/entscheidungen/log.md` ca. 74 KB / 70 Einträge, `wissen/sessions/log.md` ca. 8 KB. Der `planner` prüft die Zahlen bei der Feinplanung erneut.
- Größen-Grenze: Beim Session-Start werden `features.md`, `entscheidungen/log.md` und die Aufgabenübersicht gelesen (`AGENTS.md`, Session-Start) — genau diese Kontextkosten senkt die Rotation.

# Offene Punkte für den planner

- Endgültige Schwellenwerte für die Kandidaten-Anzeige (AK-4) festlegen und begründen.
- Parser-Grenzfälle klären: Abschnitte ohne Datumsüberschrift, Einträge, die über Monatsgrenzen verweisen, Reihenfolge „neueste zuerst“ beim Zusammenführen mehrerer Monatsdateien in der App.
- Prüfen, ob die Lese-API Archiv-Unterverzeichnisse (`archiv/`) ohne Pfadschutz-Konflikt ausliefert oder ob ein kleiner Server-Eingriff nötig ist.
- Entscheiden, ob Tagesstart oder ein eigenes kleines Modul die Rotationslogik trägt (Vorschlag: eigenes Modul, Tagesstart ruft nur auf).

# Ergebnisse

- 2026-12-13 — Fragen-Session (PM): Vorschlag erarbeitet und als A58 angelegt. Status `offen`, nicht freigegeben (Freigabe ist Menschen-Recht). Nächster Schritt: `planner` feint die Planung aus, danach wartet die Aufgabe auf die Freigabe der Projektleitung; Umsetzung erst nach Abschluss von A56 (gleiche Dateien) und nach Freigabe.
- 2026-12-13 — Fragen-Session: Aufgabe auf Weisung der Projektleitung an den Master übergeben (Postfach-Nachricht `20261213T113713412182Z-ses_d91050a25ffePiDJaKGNyS56q8`, Art `auftrag`, zugestellt in die Master-Inbox). Der Master übernimmt die weitere Steuerung: nach A56-Abschluss `planner` beauftragen, dann Freigabe bei der Projektleitung einholen.
