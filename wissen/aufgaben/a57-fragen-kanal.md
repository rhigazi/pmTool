---
type: Task
title: "A57: Fragen-Kanal – Fragen in der Aufgabe stellen und per Telegram verlinken"
description: "Worker legen offene Fragen in ihre Aufgaben-Datei statt zu warten, melden sie dem Master mit Link, und der Master schickt der Projektleitung eine Telegram-Nachricht mit der URL zur richtigen Stelle."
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

# Feinplan (TDD)

Stand 2026-12-13. Quelle ist immer `definitions/`; `tools/` ist nur der Spiegel.
Die Konventionen aus P1/P7 werden in der Aufgabe und im Entscheidungslog dokumentiert.

## P1 – Fragen/Antworten im Markdown parsen (`definitions/tools/fragen.py`, neu)

**Tests zuerst** (`definitions/tools/tests/test_fragen_kanal.py`, neu):
- `test_p1_erkennt_fragen`: Abschnitt `# Fragen an die Projektleitung` mit `Q1`/`Q2` → beide mit Nummer, Text und Zeilenbereich erkannt (AK-1, T1).
- `test_p1_ohne_abschnitt`: Aufgabe ohne Fragen-Abschnitt → leere Liste, kein Fehler.
- `test_p1_antwort_marker`: `> **Antwort (Mensch, 2026-12-13):** …` unter `Q1` → `Q1` beantwortet, `Q2` offen (AK-2, T2).
- `test_p1_antwort_per_nachtrag`: `> **Nachtrag (Mensch, …):** zu Q2: …` im `# Nachträge`-Abschnitt → `Q2` beantwortet (AK-2, T3); Nachtrag ohne `Q<N>`-Bezug beantwortet keine Frage, wird aber als allgemeiner Nachtrag erkannt.
- `test_p1_verarbeitet_marker`: `> **Verarbeitet (Worker, …):** …` markiert eine beantwortete Frage als verarbeitet; fehlt der Marker, gilt sie als „beantwortet, unverarbeitet" (Grundlage für AK-6).
- `test_p1_robustheit`: Groß-/Kleinschreibung, eingerückte Marker, CRLF und Frage ohne Antwort blockieren nicht; doppelte Marker zählen einmal.

**API:** `parse_fragen(text) -> list[Frage]` (dict mit `nummer`, `titel`, `antwort`, `quelle`, `verarbeitet`), `offene_fragen(fragen)`, `beantwortete_unverarbeitete(fragen)`.
**Konvention (AK-2):** Antwort direkt unter der Frage (`> **Antwort (Mensch, …):**`) oder per Mensch-Nachtrag mit `Q<N>`-Bezug; Verarbeitung wird mit `> **Verarbeitet (Worker, …):**` quittiert. Rein textbasiert, kein Modellaufruf.

## P2 – Nachrichtentyp `frage` und Status „wartet auf Antwort" (`definitions/tools/session.py`)

**Tests zuerst** (`test_fragen_kanal.py`, ergänzend `test_session.py`):
- `test_p2_nachrichtenart_frage`: `frage` ist in `NACHRICHT_ARTEN`; `sende_nachricht(..., art="frage")` schreibt `art`, `aufgabe`, `fragen` (Nummern), `offen` und `link` ins Nachrichten-JSON (AK-4).
- `test_p2_frage_melden_cli`: `python3 tools/session.py frage melden --aufgabe a57-fragen-kanal` liest die Aufgabe, zählt offene Fragen, sendet `art: frage` an den Master und setzt in der Registry `aufgabe` und `offene_fragen`.
- `test_p2_status_anzeige`: `cmd_status` zeigt `wartet auf Antwort: A57 (2 offene Fragen)` (AK-4, T4).
- `test_p2_keine_meldung_ohne_offene_fragen`: 0 offene Fragen → nur Hinweis, keine Nachricht, Registry-Feld `offene_fragen: 0`.
- `test_p2_master_empfaenger`: Master ist die PM-Session mit Name „Master"; ohne Master Fehler mit Hinweis auf `--an`.

## P3 – Detail-Link wiederverwenden (A56, nicht duplizieren)

**Tests zuerst** (`test_fragen_kanal.py`):
- `test_p3_link_urlencodiert`: `tagesstart.detail_link(app_url, "aufgaben/a57-fragen-kanal.md")` == `<app_url>/#/detail/aufgaben%2Fa57-fragen-kanal.md` (T5).
- `test_p3_link_sonderzeichen`: Leerzeichen und Umlaut werden korrekt urlencodiert.
- `app_url` kommt aus `config.json` (zentral über A56), kein Hartkodieren; bestehende Tests in `test_tagesstart.py` bleiben grün.

## P4 – Telegram-Format (`definitions/tools/telegram_send.py`)

**Tests zuerst** (`test_fragen_kanal.py` bzw. `test_telegram_send.py`):
- `test_p4_fragen_meldung_format`: `baue_fragen_meldung("pmTool", "A57", "2 offene Fragen", link)` == `[pmTool][A57] Fragen offen: 2 offene Fragen | Datei: <link>` (AK-5, T6).
- `test_p4_ohne_app_url`: ohne `app_url` fällt der Link auf den Pfad zurück (bestehender `_datei_link`-Vertrag).
- Keine Wiederholung ohne Änderung: gleicher Text wird nicht erneut gesendet (Vergleich mit letzter Meldung je Aufgabe).

## P5 – Wache-Befunde (`definitions/tools/session_master_worker.py`)

**Tests zuerst** (`test_fragen_kanal.py` oder `test_session_master_worker.py`):
- `test_p5_unmeldete_frage`: geclaimte Aufgabe mit offener `Q1`, aber keine `frage`-Nachricht mit `Q1` → Befund `frage_unmeldet` (AK-6, T7).
- `test_p5_gemeldete_frage_kein_befund`: `frage`-Nachricht mit `Q1` vorhanden → kein Befund.
- `test_p5_unverarbeitete_antwort`: `Q1` beantwortet, aber kein Verarbeitet-Marker → Befund `frage_unverarbeitet` (AK-6, T7).
- `test_p5_verarbeitete_antwort_kein_befund`.
- `test_p5_kein_frage_abschnitt_kein_befund`: normale Aufgaben lösen nichts aus.
- **Datenquelle:** Aufgaben-Datei der geclaimten Aufgabe plus `art: frage`-Nachrichten aller Postfächer (wie `_antwort_ids`).

## P6 – Regel in beiden AGENTS.md (AK-7)

**Tests zuerst** (`definitions/app/tests/test_agents_regel.py`):
- `test_p6_fragen_kanal_regel`: Abschnitt „Fragen-Kanal" existiert in `definitions/AGENTS.md` und `AGENTS.md`, ist byte-identisch und enthält Fragenformat, beide Antwortwege, Default-Annahme, Weiterarbeiten und Meldung an den Master.
- **Umsetzung:** Abschnitt in `definitions/AGENTS.md` pflegen, `AGENTS.md` byte-identisch spiegeln.

## P7 – Doku & Entscheidungen

- `README.md`/`definitions/README.md`: Fragen-Kanal und `session.py frage melden` kurz beschreiben.
- `wissen/features/session-kommunikation.md`: A57 als zugehörige Aufgabe verlinken.
- `wissen/entscheidungen/log.md`: Nachtrag mit `Q<N>`-Bezug und `Verarbeitet`-Marker als Konvention festhalten.

## P8 – Abschluss

- Spiegel erneuern (`bash definitions/setup.sh --force`), Root-Suite grün, `bash definitions/verify.sh` grün (AK-9).
- Doku vollständig, Commit + Push, `python3 tools/session.py release a57-fragen-kanal`, Abschlussmeldung an den Master (Aufgabe, Tests, Commit).

# Pausiert (Master, 2026-12-13)

- **Grund:** CPU-Überlast im Container (2 Kerne, Load ~6 durch parallele Voll-Suiten und `verify.sh` von A54, A56 und A57).
- **Angehalten:** A57-Session `ses_d9212280dffej0lI8XoA475zok` per `session.interrupt`. Zuletzt liefen: Werkzeug-Suite, App-Suite und `definitions/verify.sh`.
- **Stand:** Arbeitsbaum und uncommittete Änderungen bleiben erhalten (`fragen.py`, Tests, Doku). Nichts wurde verworfen.
- **Fortsetzen:** erst wenn A56 seine laufende Voll-Suite/`verify.sh` beendet hat und die Load wieder unter ~3 liegt. Der Master stößt die Session dann per `opencode run --session <ID> "<Text>"` neu an.
- **Vor dem Neustart:** `git status` prüfen und den vorhandenen Stand übernehmen, nicht überschreiben.

## Fortsetzung (2026-12-13 07:21)

- Last gefallen (Load 1.7/2.6/3.8 bei 2 CPUs) → Master hat die Session per `session.py push` wieder angestoßen, obwohl A56s `verify.sh` noch läuft. Begründung: Das Lastkriterium der Projektleitung ist erfüllt; bei erneutem Anstieg über ~4 pausiert die Master-Automation die Session wieder.
- Vorhandener Arbeitsstand (`fragen.py`, Tests, Doku) wird übernommen, nicht überschrieben.

## Erneut pausiert – Serialisierung (2026-12-13 07:30)

- **Grund:** A54, A56 und A57 arbeiten im selben Arbeitsbaum. Gemeinsame Dateien (`telegram_send.py`, `AGENTS.md`, `README`, `session.py`) mischen sich uncommittet, dadurch kein sauberer Commit, kein A50-Merge und kein Start von A51/A53. Zusätzlich zwei schwere Test-Suiten auf 2 CPUs.
- **Angehalten:** per `tools.opencode.session.interrupt` (Auftrag der Projektleitung: Sessions erst öffnen, wenn sie an der Reihe sind).
- **Reihenfolge:** A56 abschließen (verify + Commit seiner exklusiven Dateien) → A57 fortsetzen → A54 Koordinations-Commit → A50-Merge → A51, A53.
- **Fortsetzen:** Master stößt per `session.py push` an, sobald A56 fertig ist.

- 2026-12-13 08:12 (PM): Session `ses_d9212280dffej0lI8XoA475zok` geschlossen (pausiert/idle) – Neustart nach dem A50-Merge gemeinsam mit der Projektleitung.

# Fragen an die Projektleitung

## Q1: Wo wird „zuletzt gesendete Meldung je Aufgabe" gehalten?

- **Kontext:** Der P4-Wiederholungsschutz (AK-5: keine Wiederholung ohne Änderung) war im Sicherungspunkt nicht implementiert; `telegram_send.py` war bis zur A56-Commit-Meldung gesperrt.
- **Offene Entscheidung:** Wo und wie wird „zuletzt gesendete Meldung je Aufgabe" gehalten – Zustandsdatei neben der Telegram-Config, welcher Schlüssel, braucht es einen Bypass?
- **Was der Worker bis zur Antwort tut:** Nach dem Reviewer-Design mit Default-Annahme weiterarbeiten (P4 war nicht blockierend für die P1/P2/P8-Meldung).
- **Dokumentierte Default-Annahme (umgesetzt):** `.fragen_meldungen.json` im Config-Verzeichnis (`--config`-Verzeichnis), Schema `{"meldungen": {aufgabe: {"hash", "text", "zeit"}}}`; Schlüssel = normalisierte Aufgabe (`--datei`), sonst `session:<session>` bzw. `global`; Vergleich = SHA-256 über den fertigen Meldungstext, nur die letzte Meldung je Schlüssel; Schreiben erst nach erfolgreichem Versand, atomar; kaputte oder fehlende Datei gilt als leer; `--wiederholen` ist der bewusste Bypass; Aufruf: `telegram_send.py --fragen "<kurz>" --datei aufgaben/<stamm>.md`.
- **Status (2026-12-13):** Umsetzung erfolgt. Die Projektleitung kann eine Abweichung anordnen – dann Nachtrag unter Q1.

# Master-Anordnungen (2026-12-13)

- **11:31 – Keine eigene volle Testkette in A57-P8:** Kein zweites `verify.sh`, keine Root-Suite durch A57; nur fokussierte Tests plus Meldung. Der Master organisiert EINEN zentralen Tester-Lauf vor dem A54-Koordinations-Commit.
  - Präzisierung: Die volle Kette läuft nur zentral unmittelbar vor dem Push auf A56+A57. Jeder testet nur seinen eigenen Code fokussiert. Lokaler Commit ist erlaubt, der Push erst nach zentraler Kette und Master-Freigabe.
- **Nachbar-Regel:** Direkt beeinflusste Nachbarmodule werden fokussiert mitgetestet und das Ergebnis gemeldet. Fehler im Nachbarn nur melden; fixen darf man nur eigene Dateien.
- **Parallelbeschränkung aufgehoben:** A56 ist lokal committet; `session.py` und `telegram_send.py` sind bearbeitbar.
- **Push-Verbot strikt für A57:** Auch Subagenten pushen nicht. Hinweis: Die Fragen-Session hat A56+A58 ohne Zentral-Lauf gepusht – Prozess-Abweichung, vom Master vermerkt; für A57 gilt das NICHT.

# Offene Punkte (2026-12-13)

- #6: Allgemeiner Nachtrag ohne Q-Bezug hat keine API – Fix über Master/A54.
- #7: Doppelte Fragennummern werden mehrfach beantwortet/gezählt – Fix über Master/A54.
- #10: Die App zeigt `offene_fragen` (Status „wartet auf Antwort") nicht an – Fix über Master/A54.
- #11: Die Wache liest das Archiv-Postfach nicht mit → falscher `frage_unmeldet`-Befund nach der Archivierung – Fix über Master/A54.
- #12: Die Wache meldet je Frage statt gebündelt je Aufgabe – Fix über Master/A54.
- #13: `frage melden` sendet bei unverändertem Inhalt erneut ins Postfach – Fix über Master/A54.
- `# Nachträge`-Abschnitt wird nach dem Fragen-Abschnitt ausgewertet, nicht strikt in Dokumentreihenfolge (Randfall, vom coder gemeldet).
- `--wiederholen`-Bypass ohne eigenen Test (geringes Risiko).
- Spiegel `tools/` driftet (v. a. `tools/telegram_send.py`) – Sync erst zentral/`setup.sh` durch den Master (A57: kein `setup.sh --force`).
- Weiterhin offen in P8: zentraler Lauf (Root-Suite + `verify.sh` auf A56+A57) durch den Master, Push, danach `release a57-fragen-kanal`.

# Abschluss (2026-12-13)

- **Zentraler Lauf 2** (nach A54-Fixture-Fix `9772c14`): pytest Exit 0 mit 2196 passed; `verify.sh` Exit 0 mit 9/9 Schritten grün; alle 6 früheren Fixture-Rotstellen grün; keine Spiegel-Drift. Logs: `/tmp/opencode/a57-zentral2-pytest.log` + `/tmp/opencode/a57-zentral2-verify.log` (Run-1-Logs erhalten).
- **Gepusht auf main:** `101bdcc` (A57 definitions+Doku), `5060b23` (A57 Spiegel-Sync `tools/`), `9772c14` (A54-Fixture-Fix) – `git push` `0ef5417..9772c14`, danach ahead 0/behind 0. `release a57-fragen-kanal` erfolgt durch die PM-Session im unmittelbaren Anschluss an diese Pflege.
- **Nachtrag zum P8-Rest oben:** „zentraler Lauf, Push, danach release" ist damit erledigt – der zentrale Lauf war grün und der Push ist mit Master-Freigabe erfolgt.
- **Bekannte Folgepunkte (nicht erledigt):** Die unter `# Offene Punkte (2026-12-13)` gelisteten Punkte (#6, #7, #10–#13, Nachträge-Randfall, `--wiederholen`-Test, Spiegel-Sync) bleiben als bekannte Folgepunkte für Master/A54 dokumentiert; der Spiegel wurde für A57 synchronisiert, die Liste dort bleibt unverändert.
