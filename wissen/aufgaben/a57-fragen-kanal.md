---
type: Task
title: "A57: Fragen-Kanal – Fragen in der Aufgabe stellen und per Telegram verlinken"
description: "Worker legen offene Fragen in ihre Aufgaben-Datei statt zu warten, melden sie dem Master mit Link, und der Master schickt der Projektleitung eine Telegram-Nachricht mit der URL zur richtigen Stelle."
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

Die Aufgaben-Datei ist nicht nur Arbeitsauftrag, sondern auch Kommunikationskanal. Wenn ein Worker eine Entscheidung, Information oder Freigabe braucht, legt er die Fragen **in seine Aufgabe** und arbeitet parallel an allem weiter, was nicht von der Antwort abhängt. Der Master bekommt eine Meldung mit dem direkten Link und schickt der Projektleitung eine Telegram-Nachricht mit derselben URL, damit sie an der richtigen Stelle antworten kann.

# Akzeptanzkriterien

- **AK-1 (Fragenformat in der Aufgabe):** Verbindlicher Abschnitt `# Fragen an die Projektleitung` mit nummerierten Fragen (`Q1`, `Q2`, …). Jede Frage enthält: Kontext, offene Entscheidung bzw. benötigte Information, was der Worker bis zur Antwort weiterhin tun kann und eine dokumentierte Default-Annahme, falls er ohne Antwort weiterarbeiten muss.
- **AK-2 (Antwortkanal):** Die Projektleitung antwortet direkt unter der Frage (markiert, z. B. `> **Antwort (Mensch, …):**`) oder über den Mensch-Nachtrag der App. Der Worker erkennt beide Formen und ordnet die Antwort der Frage zu.
- **AK-3 (Nicht warten):** Nach dem Stellen der Fragen setzt der Worker alles um, was nicht von der Antwort abhängt; nur abhängige Teile werden blockiert und als solche gekennzeichnet. Er bleibt nicht untätig.
- **AK-4 (Worker → Master):** Eine Nachricht mit `art: frage` enthält Aufgaben-Kennung, Kurzfassung, Anzahl offener Fragen und den direkten Aufgabenlink. Status in Registry/CLI: „wartet auf Antwort" mit Aufgabe und offener Frageanzahl.
- **AK-5 (Master → Projektleitung):** Telegram-Nachricht im Format `[pmTool][<Session>] Fragen offen: <kurz> | Datei: <app_url>/#/detail/<urlencodierter Pfad>`. Der Link zeigt exakt auf die Aufgabe. Nur bei echtem Handlungsbedarf, gebündelt pro Aufgabe, keine Wiederholung ohne Änderung.
- **AK-6 (Wache):** Die Statuskontrolle erkennt offene Fragen, die noch nicht an die Projektleitung gemeldet wurden, sowie Fragen, deren Antwort vorliegt, aber noch nicht vom Worker verarbeitet wurde.
- **AK-7 (Regeln):** `AGENTS.md` und `definitions/AGENTS.md` enthalten byte-identisch die Regel zum Fragen-Kanal.
- **AK-8 (Tests):** Fragen/Antworten im Markdown werden erkannt und zugeordnet; Link-Bau mit Sonderzeichen; Telegram-Format; Status-/Wache-Erkennung. Kein Modellaufruf nötig.
- **AK-9 (Abschluss):** Root-Suite grün, Spiegel erzeugt, Stand committed und gepusht.

# Testfälle (TDD, Vorschlag für den planner)

Testdateien: neu `definitions/tools/tests/test_fragen_kanal.py`, `definitions/app/tests/test_detail.py` bei App-Anzeige.

- **T1:** Aufgabe mit `# Fragen an die Projektleitung` und `Q1`/`Q2` → beide erkannt.
- **T2:** Antwort als markierter Block unter `Q1` → `Q1` gilt als beantwortet, `Q2` nicht.
- **T3:** Antwort per Mensch-Nachtrag → wird ebenfalls zugeordnet.
- **T4:** Status „wartet auf Antwort" enthält Aufgaben-Kennung und Frageanzahl.
- **T5:** Link-Bau: `aufgaben/a57-fragen-kanal.md` → korrekt urlencodiert.
- **T6:** Telegram-Format enthält Projekt, Session, Kurzfassung und Link.
- **T7:** Wache: offene Frage ohne Meldung → Befund; Antwort vorhanden, aber nicht verarbeitet → Befund.
- **T8:** Worker arbeitet weiter: Dokument mit beantworteten und offenen Fragen blockiert nur die abhängigen Teile (Statuscheck).

# Betroffene Dateien (Vorschlag)

- `definitions/tools/session.py` (Nachrichtentyp `frage`, Statusfelder)
- `definitions/tools/session_master_worker.py` (Wache-Befunde)
- `definitions/tools/telegram_send.py` bzw. gemeinsamer Link-Helfer (aus A56)
- `definitions/tools/tests/...` (neu `test_fragen_kanal.py`)
- `AGENTS.md` und `definitions/AGENTS.md` (byte-identisch)
- `README.md`/`definitions/README.md`
- `wissen/features/session-kommunikation.md` (Zugehörige Aufgaben)

# Abhängigkeiten & Kontext

- **A54:** Master-Worker-Protokoll (Nachrichten, Status, Wache) – `frage` als Nachrichtenart ergänzen.
- **A56:** zentrale `app_url` und Link-Bau `#/detail/<pfad>` sowie Telegram-Format.
- Der Worker verliert keine Zeit: Fragen stellen und weiterarbeiten ist Pflicht (AK-3).
