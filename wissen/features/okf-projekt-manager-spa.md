---
type: Feature
title: OKF Projekt-Manager (SPA)
description: Browserbasierter Tracker auf das OKF-Bundle — Status/Zuständigkeit anzeigen, Nachträge einfügen, Aufgaben und Wellen anlegen; aus Colab gestartet, Daten bleiben die .md-Dateien des Bundles.
status: in Umsetzung
priority: hoch
---

# Ziel

Eine Ein-Personen-Oberfläche (SPA) zur Verwaltung von OKF-Projekten in Mensch-KI-Zusammenarbeit: Der Mensch sieht jederzeit Status, Zuständigkeit und offene Rückfragen, kann Nachträge anfügen und Aufgaben/Wellen anlegen — die inhaltliche Bearbeitung bleibt bei der KI. Kommunikationskanal bleiben Dateien und Status im Bundle, kein Zweitdatenbestand.

# Umfang (MVP)

- **Tracker-Funktion:** Listenansicht über die fünf Navigationspunkte mit Titel, Status (6 UI-Werte), `owner` und letzter Änderung; Filter nach Status/owner; offene Rückfragen (`Klarung`) hervorgehoben.
- **Status & owner:** `owner` umschaltbar (`mensch`/`ai`); der Mensch darf Status `Klarung`, `Geschlossen` oder `Offen` setzen (A53: `Offen` setzt bei Aufgaben `task_status: offen` und `phase: 2 Planung`, lässt `owner` und `freigabe` unverändert), Pipeline-Status bleibt KI-Sache (serverseitig geprüft).
- **Nachträge:** rein anfügendes Einfügen als `> **Nachtrag (Mensch, YYYY-MM-DD):** …` in beliebige OKF-Dateien, ohne bestehende Inhalte zu überschreiben.
- **Aufgaben & Wellen:** Anlegen im Phasen-Format (`aufgaben/<slug>.md`, `wellen/<kuerzel>.md`) inkl. Slug-Normalisierung und Aufgaben-Verknüpfung.
- **Colab-Start:** eine Zelle startet den Flask-Server und gibt den Port über die eingebaute Colab-Port-Freigabe frei (kein externer Tunnel); Daten unter `/content/pmTool/wissen/`.
- **Schutz:** Pfadschutz gegen Ausbrüche, reservierte Dateien (`index.md`/`log.md`) unangetastet, OKF-Konformität bleibt gewahrt.

# Grundlagen

- [User Stories](/projekt/user-stories/index.md) — US-1 bis US-7
- [Technische Spec](/projekt/technische-spec.md) — Architektur, Mapping, Schreibrechte, JSON-API, Testbefehle
- [Planung](/projekt/planung.md) — TDD-Aufgabenplan mit Reihenfolge und Parallelisierung

# Aufgaben

- [A1: Fundament okf_bundle.py](/aufgaben/a1-okf-bundle.md)
- [A2: Status-Mapping status.py](/aufgaben/a2-status-mapping.md) — umgesetzt, Review und Test bestanden
- [A3: Nachtrag anfügen nachtrag.py](/aufgaben/a3-nachtrag.md)
- [A4: Aufgabe anlegen neu_aufgabe.py](/aufgaben/a4-neu-aufgabe.md)
- [A5: Welle anlegen neu_welle.py](/aufgaben/a5-neu-welle.md)
- [A6: Meta-Update meta.py](/aufgaben/a6-meta.md)
- [A7: Server-Gerüst und Start server.py](/aufgaben/a7-server.md)
- [A8: Lese-API](/aufgaben/a8-api-lesen.md)
- [A9: Schreib-API](/aufgaben/a9-api-schreiben.md)
- [A10: Frontend-Gerüst](/aufgaben/a10-frontend-geruest.md)
- [A11: Listenansicht](/aufgaben/a11-liste.md)
- [A12: Detailansicht](/aufgaben/a12-detail.md)
- [A13: Formulare Aufgabe und Welle](/aufgaben/a13-formulare.md)
- [A14: Entscheidungen- und Projekt-Ansicht](/aufgaben/a14-projekt-ansicht.md)
- [A15: setup.sh/verify.sh erweitern](/aufgaben/a15-setup-verify.md)
- [A16: Colab-Startzelle start_colab.py](/aufgaben/a16-start-colab.md)
- [A17: End-to-End-Absicherung](/aufgaben/a17-e2e.md)
- [A62: Mehrere Aufgaben in der Übersicht auf einmal umstatusieren](/aufgaben/a62-mehrfach-status-aenderung.md) — abgeschlossen (von der Projektleitung abgenommen)
- [A63: Bulk-Auswahl auf alle Übersichtseinträge erweitern](/aufgaben/a63-bulk-auswahl-alle-eintraege.md) — abgeschlossen (verworfen – durch A64 ersetzt)
- [A64: Übersicht zeigt nur Aufgaben](/aufgaben/a64-uebersicht-nur-aufgaben.md) — umgesetzt, zur Abnahme

# Stand

Teil-Umsetzung A2 (`status.py`) abgeschlossen: Review ohne kritische Befunde, 44 Tests grün, Gesamtsuite 99 passed. Übrige Aufgaben offen.

**A53 (Status-Rücksetzung auf `Offen`, 2026-12-14):** P1–P4 umgesetzt — `meta.setzen`/`POST /api/meta` akzeptieren `Offen` (bei Aufgaben `task_status: offen` + `phase: 2 Planung`, bei Wellen `status: Offen`; `owner`/`freigabe` unverändert, `freigabe` bleibt 403); die Detailansicht hat den dritten Status-Knopf `Offen`. Review FREIGEGEBEN, Doku nachgezogen; zentraler Lauf und Abnahme stehen aus.

**A62 (Mehrfachauswahl + Statuswechsel in der Übersicht, 2026-12-17):** P1–P5 umgesetzt — nur die Hauptübersicht bietet je auswahlfähiger Aufgabe (`typ: Task`, nicht `schreibgeschuetzt`) eine Checkbox und bei Auswahl die Aktionsleiste mit Zähler, `Klarung`/`Geschlossen`/`Offen` und „Auswahl aufheben“; der Statuswechsel ruft `POST /api/meta` sequenziell je Aufgabe mit `{ path, status }` auf (Menschen-Kanal, kein Batch-Endpunkt), lädt unter Erhalt von Filtern/Suche/Welle neu und meldet Erfolg mit Anzahl bzw. Teilfehler mit Titeln („Geändert“/„Nicht geändert“, fehlgeschlagene bleiben ausgewählt). Die Listen-API liefert additiv `schreibgeschuetzt`; Schreibschutz (403), Sperren (409) und Prüfungen (400) bleiben serverseitig. Tests: `test_mehrfach_status_ui.py` **23 passed**, direkt betroffene Nachbartests **592 + 241 passed**. Am 2026-12-18 von der Projektleitung abgenommen und abgeschlossen (Phase 8). Details in [A62](/aufgaben/a62-mehrfach-status-aenderung.md).

**A63 (Bulk-Auswahl auf alle Übersichtseinträge, abgeschlossen/verworfen 2026-12-18):** Durch A64 überholt — die Projektleitung hat A63 im Chat abgeschlossen (verworfen); die Mehrfachauswahl bleibt auf Aufgaben (`typ: Task`) beschränkt. Die A63-Commits `0c6c039`, `2fae2d1`, `e52ed16` sind in A64 (`19b2930`) zurückgenommen: `lesbar`-Feld entfernt, `istAuswahlfaehig` wieder `typ === "Task" && schreibgeschuetzt !== true`, Meldungstexte wieder „Aufgabe/Aufgaben" bzw. „Keine Aufgabe geändert.", `test_lesbar_server.py` gelöscht, A63-Tests entfernt. Details in [A63](/aufgaben/a63-bulk-auswahl-alle-eintraege.md).

**A64 (Übersicht zeigt nur Aufgaben, 2026-12-18):** P1–P3 umgesetzt — die Übersicht filtert in der UI (`liste.js`, `nurAufgaben`) auf `typ === "Task"`: Tabelle, „Zuletzt geändert" und „Offene Rückfragen (Klarung)" zeigen konsistent nur Aufgaben; Wellen-Metadaten für Wellen-Filter und Spalte „Welle" kommen weiterhin aus der Rohantwort `/api/overview` (kein Zusatz-Request), Tagesplan-Block/SVG bleibt. `/api/overview`, `/api/aufgaben` und `/api/wellen` sowie die anderen Ansichten bleiben unverändert; A63 ist zurückgenommen, A62 gilt unverändert (Auswahl nur für Aufgaben, Meldungen „Aufgabe/Aufgaben"). Tests: neue `test_uebersicht_nur_aufgaben.py` (17 Tests), Fokuslauf **609 passed**, Nachbartests **431 passed**, 0 failed; Review **FREIGEGEBEN**, Moli-Szenario **BESTANDEN** (6/6 Schritte, 0 Produktfehler). Doku nachgezogen (README, Technische Spec, Projekt-Log, Entscheidungslog); zur Abnahme durch die Projektleitung.
