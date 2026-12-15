---
type: Task
title: "A39: Gemeinsame Test- und Abstimmungsrunde + README-Abschluss"
description: Nach Abschluss aller ausstehenden Features ausgiebig testen (mit der Projektleitung),
  feststellen was für sauberes Zusammenarbeiten noch fehlt — danach die README im Repo final aktualisieren.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: hoch
assigned_to: coder
owner: mensch
aktuell: ""
freigabe: true
---

# Ziel

Vorgabe der Projektleitung (2026-11-15): „Wenn wir alle ausstehenden Features fertig haben, machen wir erst mal eine Pause und testen ausgiebig, um festzustellen was noch fehlt um gemeinsam sauber zu arbeiten. Wenn du alles fertig hast, aktualisiere die Dokumentation in der Readme im Repo."

Damit ist A39 der **Abschluss-Meilenstein** der aktuellen Feature-Strecke:
1. **Gemeinsame Test- und Abstimmungsrunde** mit der Projektleitung — ausgiebiges Durchspielen des Gesamt-Workflows (App: Listen/Filter/Suche/Detail/Nachträge/Anlegen/Wellen-Zuordnung/Freigabe/Unter-Aufgaben/Arbeitsstatus/Neues-Projekt-Flow; CLI: PM-Workflow, Push-Regeln, Freigabe-Gate) und Erhebung: **Was fehlt für sauberes Zusammenarbeiten?**
2. **README-Abschluss:** Die `README.md` im Repo wird auf den finalen Stand aktualisiert (Nutzung, Befehle, Abläufe, neuer Workflow inkl. Freigabe-Gate/Neues-Projekt-Flow, Teststand).

# Akzeptanzkriterien (vorläufig, PM schärft in der Runde)

- **AK-1:** Alle ausstehenden Features sind abgeschlossen, bevor die Runde startet (A28–A38 inkl. A33-Batches; A22/A21 nach Priorität der Projektleitung).
- **AK-2:** Die Testrunde läuft mit der Projektleitung gemeinsam (App + CLI); Ergebnis ist eine dokumentierte Lückenliste „was fehlt für sauberes Zusammenarbeiten" (jeder Punkt: Beobachtung, Auswirkung, Vorschlag).
- **AK-3:** Aus der Lückenliste werden — nach Priorisierung durch die Projektleitung — Folgeaufgaben abgeleitet (ID + Titel + Sofort-Push-Regel).
- **AK-4:** `README.md` spiegelt den Abschlussstand (Installation/Start, Neues-Projekt-Flow, Arbeitsweise, Freigabe-Gate, Teststand mit festem Zählumfang); Test-Befehle lauffähig.
- **AK-5:** Danach bewusste **Pause** — kein neuer Feature-Takt ohne Weisung der Projektleitung.

# Testfälle (TDD)

Keine Code-Tests — Prüfschritte des `documenter`/PM: README-Befehle im frischen Klon durchspielen (Copy-Paste-Test), Lückenliste im Entscheidungs-/Projekt-Log.

# Kontext

- **Vorgabe der Projektleitung 2026-11-15** (Menschen-Kanal) — als Entscheidung im Entscheidungslog festgehalten.
- Startbedingung: Feature-Strecke A28–A38 + A33-B1–B9 abgeschlossen (Review/Testphase je Aufgabe).
- `owner: mensch` — die Projektleitung führt die Testrunde gemeinsam mit dem PM.

# Betroffene Dateien

- `README.md` (final), `docs/uebergabeprotokoll.md`, `wissen/entscheidungen/log.md`, `wissen/log.md`, `wissen/features.md`.

# Fragen an die Projektleitung

Stand 2026-12-14 (PM, Session `ses_d8c68faecffe0zfOCEqZ9MWFCx`). Vorgabe der Projektleitung im Chat: „alle Fragen an den Master schicken" — die Fragen liegen hier und werden zusätzlich per `session.py frage melden` an die Master-Session gemeldet.

**Q1 — Runde oder Abschluss ohne Runde?**
Kontext: A39 ist seit 2026-11-16 in Phase 6; die gemeinsame Runde (S1–S16) ist nie gelaufen, Test-Befunde der Projektleitung liegen nicht vor. Offene Entscheidung: (a) gemeinsame Testrunde jetzt durchführen, (b) A39 ohne Runde abschließen (README/Teststand final, Lückenliste final, Aufgabe schließen), (c) nur AK-4 (README) nachziehen und Runde später. Bis zur Antwort: keine. Default-Annahme: (a) — die Runde ist Kern des Ziels; ich bereite die Szenarien vor.

**Q2 — Szenarioliste S1–S16 existiert nicht.**
Kontext: Nur die technischen UI-Szenarien S1–S5 sind belegt; eine Liste S1–S16 ist nirgends dokumentiert (Rundenzahl stammt aus der Statuszeile). Offene Entscheidung: Soll ich S1–S16 als konkrete Prüfschritte (App + CLI) entwerfen und wer gibt sie frei? Bis zur Antwort: Entwurf vorbereiten. Default-Annahme: Ich entwerfe sie, Freigabe durch die Projektleitung vor der Runde.

**Q3 — README-Zahlen und Lock-Konflikt.**
Kontext: `README.md` nennt App 1690 / Root 1789 (Stand 2026-11-16), aktuell sind es 2234 (Root) bzw. 1994. Gleichzeitig ist `definitions/README.md` durch die A60-Session geändert (uncommitted) und `wissen/features.md`/`wissen/log.md` sind durch A53/A60 gesperrt — der `claim` für A39 scheitert genau daran. Offene Entscheidung: Soll ich die README-Zahlen erst nach Abschluss von A53/A60 nachziehen (Konfliktvermeidung) und bekommt A39 dafür eine eingegrenzte Sperre? Bis zur Antwort: Zahlenstand erheben, nichts schreiben. Default-Annahme: Nachziehen erst nach A53/A60, A39 erhält eine Sperre ohne `features.md`/`log.md`.

**Q4 — A21-Fenster-Smoke.**
Kontext: Der Desktop-Modus ist abgeschlossen, der echte Fenster-Smoke (pywebview) braucht eine Maschine mit Display und steht als Abnahme-Restvermerk. Offene Entscheidung: Restvermerk akzeptieren oder Nachweis verlangen (dann braucht es eine Display-Umgebung)? Bis zur Antwort: offen lassen. Default-Annahme: Restvermerk bleibt, A39 schließt ihn nicht.

**Q5 — K-Klammern der Lückenliste (Abschnitt 3).**
Kontext: Noch offen sind u. a. A40-K1 (`-e` statt `-f`), A40-K4 (`WISSEN_DATEIEN` doppelt gepflegt, Drift-Risiko), A36-K5 (Kosmetik), A38-K3 (CSS `.anker-ziel`), A38-K6 (bewusst keine Aktion). Offene Entscheidung: Welche davon sind Pflicht für den A39-Abschluss, welche werden Folgeaufgaben, welche bleiben bewusst offen? Bis zur Antwort: Liste priorisieren. Default-Annahme: A40-K1/K4 als Folgeaufgaben (Drift-Risiko), Rest dokumentiert offen.

**Q6 — A39 fehlt im Tagesplan 2026-12-14.**
Kontext: `wissen/sessions/tagesplan.md` führt A58/A59/A60/A53, aber A39 nicht — der Abschluss-Meilenstein ist aus der Planung gefallen. Offene Entscheidung: Soll der Master A39 einsortieren (und vor oder nach A58/A59-Push)? Bis zur Antwort: unabhängige Vorarbeit. Default-Annahme: A39 nach dem zentralen Lauf/Push einsortieren.

## Antworten des Masters (2026-12-14, nach Crash-Recovery)
**Q1 – Runde oder Abschluss:** (a) gemeinsame Runde durchführen, aber erst nach dem zentralen Lauf und dem Push
des Tagesstands (Tagesplan Schritt 10). Ohne Runde wird A39 nicht geschlossen.
**Q2 – Szenarioliste:** Der Entwurf S1–S16 in dieser Datei ist die verbindliche Liste; der Master gibt ihn hiermit
frei. Die Projektleitung bestätigt ihn unmittelbar vor der Runde, Änderungen sind bis dahin eingesammelt.
**Q3 – README-Zahlen und Sperre:** Zahlen erst nach A53/A60 nachziehen. A39 erhält eine eingegrenzte Sperre auf
`README.md`/`docs/` — **ohne** `wissen/features.md` und `wissen/log.md`; die Claim-Blockade löst der Master über
die Datei-Sperren (A51).
**Q4 – A21-Fenster-Smoke:** Der Restvermerk bleibt bestehen (keine Display-Umgebung im Container); A39 schließt
ihn nicht und führt ihn in der Lückenliste weiter.
**Q5 – K-Klammern:** A40-K1 (`-e` statt `-f`) und A40-K4 (`WISSEN_DATEIEN` doppelt gepflegt) werden Folgeaufgaben
mit Sofort-Push nach Annahme; A36-K5, A38-K3 und A38-K6 bleiben dokumentiert offen (bewusst keine Aktion).
**Q6 – A39 im Tagesplan:** Erledigt — A39 steht als Schritt 10 in `wissen/sessions/tagesplan.md`.

## Vorschlag Szenarioliste S1–S16 (Entwurf 2026-12-14, offen zu Q2)

Je Szenario: Prüfschritt → Erwartung. Befunde kommen mit Beobachtung/Auswirkung/Vorschlag in `docs/lueckenliste-a39.md` Abschnitt 1.

| # | Bereich | Prüfschritt | Erwartung |
|---|---|---|---|
| S1 | App Start/Übersicht | App öffnen, Liste laden, Filter (Status/Welle/owner) und Suche kombinieren | Treffer konsistent, keine Konsolenfehler |
| S2 | App Detail | Detail öffnen, Log-Anker aus Entscheidungs-/Projekt-Log anspringen | Sprung landet am Abschnitt, Hervorhebung sichtbar |
| S3 | App Anlegen | Neue Aufgabe aus der App anlegen (ohne `aNN-`), annehmen + Kennung vergeben | Datei + Index-Eintrag sofort da, Status `offen`, `owner: ai` |
| S4 | App Nachträge | Mensch-Nachtrag mit `Q<N>`-Bezug schreiben, Worker quittiert | Nachtrag erscheint, Antwort/Verarbeitet-Kette vollständig |
| S5 | Freigabe-Gate | Freigabe über App-Knopf; Gegenprobe `POST /api/meta` mit `freigabe: true` | App setzt frei, API endet 403 |
| S6 | Wellen | Welle zuordnen, ohne Wellen-Freigabe beauftragen, dann Welle freigeben | Erst gesperrt (UND-Gate), nach Freigabe frei |
| S7 | Unter-Aufgaben | Unter-Aufgabe `A{xxx}.{uuu}` anlegen und in der Detailansicht prüfen | Genau eine Ebene, Kennung/Dateiname korrekt, Tastaturbedienung (A11y-Klammer) |
| S8 | Arbeitsstatus | Subagent beauftragen, „Was passiert gerade" prüfen | Rolle + Tätigkeit sichtbar, `aktuell` gepflegt |
| S9 | Schreibschutz | Fremd gehaltene Datei bearbeiten lassen | `schreibgeschuetzt`-Signal statt stillem Überschreiben |
| S10 | Sessions | Reiter Sessions: Einträge, Sperren, Postfach; falschen Eintrag zur Löschung markieren | Anzeige vollständig, Markierung über Menschen-Kanal |
| S11 | Neues Projekt | `start.sh` in Ziel mit `wissen/`, dann `--neu` | Interaktiver Reset-Vorschlag mit Backup, kein Datenverlust |
| S12 | CLI Sperren | `claim` auf belegte Aufgabe, paralleler zweiter `claim`, `release` | Konflikt mit Halter genannt, kein Doppel-Claim, Freigabe räumt auf |
| S13 | CLI Postfach | `nachricht senden` + `postfach lesen/quittieren`, `frage melden` | Nachricht kommt an, Quittung sichtbar, Master-Meldung mit Detail-Link |
| S14 | CLI Tagesstart/Plan | `tagesstart.py`, `tagesplan.py pruefen`/`naechster` | Startprompts korrekt, Plan ohne Befunde, nächster Schritt stimmt |
| S15 | Verteilung | Frisches Ziel: `setup.sh`/`setup.sh --wissen`, `verify.sh` | Exit 0, Gerüst-Hinweis nur ohne `--wissen`, Quelle↔Spiegel byte-gleich |
| S16 | Doku/README | README-Befehle im frischen Klon Copy-Paste, Testzahlen gegen Lauf | Befehle laufen, Zahlen stimmen mit Suite überein |

# Ergebnisse
## 2026-11-16 — PM/tester/documenter: Technische Testrunde + README-Abschluss erledigt

- **Gemeinsame Test-/Abstimmungsrunde (technische Seite) abgeschlossen:** Sammellauf-Welle 2026-11-16 bestanden (App 1690/1690, Root 1789/1789, `verify.sh` Exit 0, Verteilungs-Probe sauber, UI S1–S5 + Kurzchecks ohne Konsolenfehler). **Lückenliste** `docs/lueckenliste-a39.md` dokumentiert alle Befunde (V1 Verify/Teilgerüst → per A40 behoben, V2 Moli-Version, V3 Szenario-Ausführung, A11y-Vermerk V1 der Endrunde) inkl. Folgeaufgaben-Kandidaten und Prozess-Lektionen (W6 Commit-Schnitt, Anrainer-Zahlen mit Datei-Satz).
- **README final aktualisiert:** Abschlussstand A1–A38 + A40–A42, Funktionen (inkl. A35/A36/A38/A21), Test-Endzahlen 1690/1789, A40-Teilgerüst-Hinweis, Desktop-Abschnitt.
- **Offen (diese Aufgabe bleibt aktiv):** (1) **Test-Befunde der Projektleitung** — keine eingegangen bis 2026-11-16 Abend (Klon `/content/pmTool-test` nicht vorhanden, Telegram-Rückfrage offen); (2) **Abnahme-Restvermerk A21:** Fenster-Smoke des Desktop-Modus auf einer Maschine mit Display; (3) K-Klammern der Lückenliste (Abschnitt 3). Nach Eingang der Befunde: Folgeaufgaben ableiten (ID + Titel + Sofort-Push) und A39 schließen.


Noch keine Einträge. Der `documenter` pflegt hier je Übergabe Datum, Rolle (coder/reviewer/tester), Ergebnis, Befunde, offene Punkte und Belege.
- 2026-12-12 (PM): **Gemeinsame Testrunde gestartet** (Freigabe der Projektleitung, Entscheidung „Jetzt starten"). App läuft auf Port 5000 (bestehender Server). Offene Punkte aus 2026-11-16 bleiben: Test-Befunde der Projektleitung, A21-Fenster-Smoke (Display nötig), K-Klammern der Lückenliste. Befunde der Runde werden in `docs/lueckenliste-a39.md` Abschnitt 1 gesammelt (je Punkt: Beobachtung, Auswirkung, Vorschlag).
- 2026-12-15 (PM, Vorbereitung): **Testrunde S1–S16 und README für die gemeinsame Runde vorbereitet.** Neue Prüfliste `docs/a39-testrunde.md` mit konkreten Schritten, Befehlen, Test-Instanz-Hinweis (`/content/pmTool-test`) und Befundprotokoll; `docs/lueckenliste-a39.md` verlinkt darauf. `README.md` auf Stand 2026-12-15 gebracht: Status/Abgeschlossene Aufgaben, Testzahlen (Lauf 4: 2590 passed; aktuell 1984 App- + 608 Werkzeug-Tests gesammelt), neue Arbeitsweise (Aufgabe einzeln + Push je Aufgabe), Tagesplan/SVG-Diagramm, Sessions/Log-Archivierung, QMD/Graphify. Offen: gemeinsame Runde mit der Projektleitung, Befunde in der Lückenliste, Folgeaufgaben A40-K1/K4 nach Bestätigung, Abschluss/Übergabe.
- 2026-12-15 (Projektleitung, Chat): **abgeschlossen ohne gemeinsame Testrunde.** Die Projektleitung testet im nächsten neu angelegten Projekt; bei Fehlern wird A39 über den „Offen"-Knopf (A53) wieder geöffnet. Status auf `abgeschlossen`, Phase 8, Live-Status geleert.
