---
type: Task
title: "A50: Sperr-Durchsetzung und Session-Regeln"
description: Sperren in der Schreib-API durchsetzen (nur für Session-Aufrufer) und die verbindlichen Regeln für Claim, Postfach, Abgleich und Release in AGENTS.md verankern.
task_status: abgeschlossen
phase: 8 Abgeschlossen
aktuell: ""
priority: hoch
assigned_to: coder
feature: /features/session-kommunikation.md
welle: wellen/w3.md
owner: ai
freigabe: true
---

# Ziel

Sperren nützen nur, wenn sie befolgt werden. A50 verbindet die Werkzeuge aus A45–A49 mit dem Alltag: Die Schreib-API prüft Sperren, `start.sh` räumt beim Start auf, und beide `AGENTS.md` enthalten dieselbe verbindliche Regel „claimen → arbeiten → freigeben, Postfach bei jedem Rundenwechsel lesen, fremde Sperren nie brechen".

# Akzeptanzkriterien

- **AK-1 (API-Durchsetzung):** Die Schreib-Endpunkte (`/api/task`, `/api/nachtrag`, `/api/meta`, `/api/welle`) prüfen die Sperre **nur für Anfragen mit Session-Kopf** `X-Session-Id`: Aufgabe frei oder vom Aufrufer gehalten → erlaubt; von einer anderen Session gehalten → **409** mit Halter und Dateien. Anfragen **ohne** Kopf (menschliche App) bleiben erlaubt, die UI zeigt bei gesperrten Aufgaben aber eine Sperr-Warnung mit Halter.
- **AK-2 (Regeln, byte-identisch):** `AGENTS.md` und `definitions/AGENTS.md` enthalten denselben Abschnitt „Session-Koordination": Start-Abgleich, Claim vor jeder Beauftragung, Halter = Arbeitssession (Unter-Agenten verliehen), Postfach bei jedem Rundenwechsel, Release nach Abschluss, fremde Sperren nie brechen (nur Abgleich/Menschen-Kanal), Reiter „Sessions".
- **AK-3 (Start):** `start.sh` ruft beim Start den Abgleich auf (best effort, mit `--dry-run`-/`PYTEST_CURRENT_TEST`-Schutz), damit nach einem Neustart zuerst der reale Session-Bestand ermittelt wird.
- **AK-4 (Doku):** README (bzw. `definitions/README.md`) beschreibt Sperr-Semantik, Lease, Menschen-Kanal und das Postfach.
- **AK-5 (Tests):** Regel-Dateien byte-identisch; `start.sh`-Test (Abgleich wird aufgerufen/übersprungen); API-Tests für 409, Freigabe durch eigenen Halter und Menschen-Ausnahme.
- **AK-6 (Abschluss):** Root-Suite grün, Spiegel erzeugt, Stand committed und gepusht.

# Testfälle (TDD)

Testdateien: `definitions/app/tests/test_sperr_durchsetzung.py` (neu), `definitions/app/tests/test_agents_regel_session.py` (neu), `definitions/app/tests/test_start_skript.py` (erweitern).

- **T1:** POST `/api/meta` mit `X-Session-Id` einer fremden Halterin → 409, Meldung mit Halter, Datei unverändert.
- **T2:** Gleiche Anfrage von der Halterin → 200.
- **T3:** Ohne Session-Kopf (Mensch) → 200 (kein 409).
- **T4:** Aufgabe ohne Sperre → 200 mit Session-Kopf.
- **T5:** Beide `AGENTS.md` enthalten den Abschnitt und sind sha256-gleich.
- **T6:** `start.sh` ruft `session.py aufraeumen` auf; `--dry-run`/`PYTEST_CURRENT_TEST` → nicht.
- **T7:** UI zeigt bei gesperrter Aufgabe einen Warnhinweis (DOM-Test).

# Betroffene Dateien

`definitions/app/server.py`, `definitions/app/tests/test_sperr_durchsetzung.py` (neu), `definitions/app/tests/test_agents_regel_session.py` (neu), `definitions/app/tests/test_start_skript.py`, `definitions/AGENTS.md`, `AGENTS.md`, `start.sh`, `README.md`, `definitions/README.md`, ggf. `definitions/app/static/js/detail.js`.

# Kontext

- Design-Konzept siehe [Entscheidungslog](/entscheidungen/log.md) 2026-12-12 und [Feature Session-Kommunikation](/features/session-kommunikation.md).
- Abhängigkeiten: [A47](/aufgaben/a47-aufgaben-claim.md) (Sperren), [A48](/aufgaben/a48-session-postfach.md) (Postfach), [A49](/aufgaben/a49-sessions-reiter.md) (Sichtbarkeit).
- Bewusste Grenze: Direkte Datei-Edits von Subagenten können nicht hart abgefangen werden – die Regel ist verbindlich, die API-Prüfung ist die zweite Barriere. Harte Durchsetzung ist [A51](/aufgaben/a51-datei-locks.md).
- Folgeauftrag aus dem A47-Review (W2/H10): `session_abgleich._sperrdateien_der_session` auf das A47-Sperrformat (`wissen/aufgaben/.sperren/<aufgabe>.lock`) umstellen, damit der Start-Abgleich tote A47-Sperren einsammelt (Feature-Regel „keine stehenbleibende Sperre"). Außerdem soll `setup.sh` das Ignore-Muster `wissen/aufgaben/.sperren/` in Zielprojekte verteilen, falls [A52](/aufgaben/a52-session-ignore-verteilung.md) das nicht bereits übernimmt.

# Ergebnisse

- 2026-12-12 (PM): Aufgabe von der Projektleitung beauftragt („lege alle Aufgaben in Welle 3 an"), als A50 angelegt; Planung durch `planner` folgt. Freigabe steht aus (Menschen-Recht).

- 2026-12-13 08:12 (PM): Session `ses_d926e7bb6ffea6T9rBrEICFc7u` geschlossen (pausiert/idle) – Neustart nach dem A50-Merge gemeinsam mit der Projektleitung.
- 2026-12-14 (Master): **Stand präzisiert und A50-P1 beauftragt.** F4/F5/F7/F8 sind als A50-P2 (Regeln in beiden `AGENTS.md`) und A50-P3 (Start-Abgleich, Sperr-Einsammeln, Ignore-Verteilung) in `main` bzw. im Baum umgesetzt. Offen ist **A50-P1 (API-Durchsetzung für Session-Aufrufer)**: 409 nur bei `X-Session-Id` und fremdem Halter, ohne Kopf weiter erlaubt, UI-Warnung bei gesperrter Aufgabe, Tests T1–T6. Neue Session `ses_d8da41a90ffeX585ROaKZYhyG1` („A50 – Sperr-Durchsetzung", Rolle coder) per Postfach + Push beauftragt; Basis-Branch `sicherung/tagesschluss-2026-12-13`, kein Push, keine volle Kette. Tabu für diese Session: `AGENTS.md`/`definitions/AGENTS.md` (A59), README, `session.py`, `tagesstart.py`, `log_rotation.py` (A58).

- 2026-12-14 (A50-Session): **A50-P1 umgesetzt, geprüft und lokal committed (`4f51b8c`, kein Push).** Helper `sperre_fuer_pfad`/`pruefe_schreibsperre` + `SperreFehler` in `sessions_api.py`; `X-Session-Id`-Guard (nur bei fremdem Halter) in `/api/meta`, `/api/nachtrag`, `/api/task` (parent), `/api/welle` (Defense-in-Depth); 403 vor 409; `sperre` in `/api/file`; UI-Hinweis `detail-session-sperre-hinweis` (`role=status`, `textContent`). Tests: `test_sperr_durchsetzung.py` 49, `test_sperr_ui.py` 8, Vertrag `test_arbeitsstand.py` um `sperre` ergänzt; 625 fokussierte Tests grün. Reviewer 2 Runden (H1/M1–M4 behoben, keine kritischen/hohen Befunde offen). Tester: Moli S1–S4 bestanden (Warnung/kein Hinweis/XSS/keine Aktionsänderung). **Hinweise:** `/api/welle` kann konstruktionsbedingt kein 409 liefern (neue Wellen sind nie gesperrt; Überschreibschutz liegt in `_freier_pfad`), T5 deckt daher drei blockierbare Endpunkte ab — Plan-F2-Zeile 9 ist damit fachlich überholt (PM-Entscheid/Doku offen). `test_arbeitsstand.py` enthält im Arbeitsbaum zusätzlich A58-Felder (`fortsetzung`/`archiv`), die bewusst **nicht** im A50-Commit sind. Abnahme durch die Projektleitung steht aus.
- 2026-12-14 (Master, Abnahme-Vorbereitung): Status auf `zur Abnahme` gesetzt, Planung nachgezogen (`/api/welle` kann kein 409 — Testfall 5 auf die drei blockierbaren Endpunkte präzisiert, Begründung in `wissen/projekt/planung.md`). Der zweite Hinweis (A58-Felder `fortsetzung`/`archiv` in `test_arbeitsstand.py`) geht per Postfach an A58. Fokussierte Tests 625 grün, Reviewer/Tester-Ergebnisse dokumentiert; **kein Push des Codes durch die Session** — Push auf den Sicherungs-Branch erfolgt durch den Master.

- 2026-12-14 (Projektleitung): **abgenommen.** Status auf `abgeschlossen` gesetzt, Live-Status geleert; Stand lokal `4f51b8c` (A50-P1) + `421c75c` (Protokoll), kein Push.

- 2026-12-14 (Abnahme der Projektleitung, Chat): **„A50 abgenommen"** — A50-P1 (API-Sperr-Durchsetzung 409 + UI-Warnung) ist fachlich abgenommen. Umsetzung lokal `4f51b8c`, auf dem Sicherungs-Branch gepusht (`67909e1`). Aufgabe auf `abgeschlossen` gesetzt. Offen bleibt nur der **zentrale Lauf + main-Merge** durch den Master (läuft, sobald A59/A60/A58-P13 fertig sind).
