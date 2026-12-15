---
type: Task
title: "A53: Aufgaben aus Klärung oder Abschluss wieder auf offen zurücksetzen"
description: In der Detailansicht einer Aufgabe „Offen“ setzen können, wenn Informationen nachgetragen wurden oder eine Abnahme nicht möglich ist; owner bleibt unverändert, phase geht auf Planung zurück, damit der Agent die Aufgabe weiterführt.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: hoch
assigned_to: coder
feature: /features/okf-projekt-manager-spa.md
owner: ai
aktuell: ""
freigabe: true
---

# Ziel

Wer eine Aufgabe in den Zuständen `in Klärung`/`zur Abnahme` (UI: **Klarung**) oder `abgeschlossen` (UI: **Geschlossen**) vorfindet, kann sie in der App wieder auf **Offen** setzen. Anlass sind nachgetragene Informationen oder eine nicht mögliche Abnahme: Die Aufgabe soll danach wieder im Agenten-Lauf weitergeführt werden können.

Die Rücksetzung schreibt:

- `task_status: offen` (bei Dateien ohne `task_status`, z. B. Wellen: `status: Offen`),
- bei Aufgaben zusätzlich `phase: 2 Planung`,
- **nicht** `owner` — die Zuständigkeit wird weiterhin separat umgeschaltet,
- **nicht** `freigabe` — das bleibt ein Menschen-Recht.

Die vorhandenen Zielstatus `Klarung` und `Geschlossen` bleiben erhalten (Entscheidung R1 wird um `Offen` erweitert).

# Akzeptanzkriterien

- **AK-1 (API):** `POST /api/meta` akzeptiert `status: "Offen"`; bei Aufgaben mit `task_status` wird `task_status: offen` geschrieben, bei Dateien ohne `task_status` (z. B. Wellen) `status: Offen`.
- **AK-2 (Phase):** Bei Zielstatus `Offen` und vorhandenem `phase`-Feld wird `phase: 2 Planung` gesetzt; Dateien ohne `phase` bleiben unverändert.
- **AK-3 (owner):** `owner` bleibt bei der Rücksetzung unverändert (weder gesetzt noch entfernt).
- **AK-4 (Schutz):** `freigabe` bleibt unberührt; der bestehende 403-Pfad für `freigabe` bleibt bestehen.
- **AK-5 (UI):** In der Detailansicht ist die Rücksetzung auf `Offen` bei den UI-Status `Klarung` und `Geschlossen` bedienbar (z. B. dritter Status-Knopf „Offen“ oder eigene Aktion „Zurück auf offen“); Parallelklicks sind gesperrt, Fehler werden wie bisher angezeigt.
- **AK-6 (Regression):** Bestehendes Verhalten für `Klarung`/`Geschlossen` und alle übrigen Meta-Felder bleibt unverändert; die Suite ist grün.

# Testfälle (TDD)

Testdateien beim Planen bestimmen (voraussichtlich `definitions/app/tests/test_meta.py`, `test_api_schreiben.py`, `test_status.py`/`test_detail.py` bzw. die zuständigen UI-Tests).

- **T1:** `meta.setzen(pfad, status="Offen")` schreibt bei einer Aufgabe `task_status: offen` und `phase: 2 Planung`.
- **T2:** `status="Offen"` bei einer Welle ohne `task_status`/`phase` schreibt `status: Offen` und fügt kein `phase` hinzu.
- **T3:** `owner` und `freigabe` bleiben bei der Rücksetzung unverändert; `freigabe` mitzugeben bleibt ein Rechtefehler (403).
- **T4:** API-Test: `POST /api/meta` mit `status: "Offen"` liefert 200 und das neue Frontmatter; unbekannte Statuswerte weiterhin 403.
- **T5:** UI-Test: Im Detail ist `Offen` bei `Klarung` und `Geschlossen` verfügbar, löst genau eine Schreibaktion aus und sperrt Parallelklicks.
- **T6:** Regression: `Klarung` und `Geschlossen` funktionieren unverändert.

# Betroffene Dateien

`definitions/app/meta.py`, `definitions/app/static/js/detail.js`, zugehörige Tests unter `definitions/app/tests/`, ggf. `definitions/app/static/style.css`; Spiegelungen in `app/`/`tools/` je nach Projektlayout. Dokumentation: Entscheidungslog (R1-Erweiterung), `wissen/features.md`/Feature-Datei nach Umsetzung.

# Kontext

Die Projektleitung meldete am 2026-12-13: „Mir fehlt die Möglichkeit, Aufgaben, die in Klärung stehen, wieder auf offen umzustellen, wenn ich Informationen nachgetragen habe oder eine Abnahme nicht möglich ist. Aus der Aufgabe heraus muss ich sie zurück auf offen stellen können, damit sie durch den Agenten weitergeführt werden kann.“

Abgestimmte Eckpunkte (Projektleitung, 2026-12-13): Rücksetzung aus **Klärung und Geschlossen**; `owner` **nicht** automatisch ändern; `phase` auf **Planung** zurücksetzen.

## Session geschlossen bis A50-Merge (2026-12-13 07:36)

- Session `ses_d9268761dffebjIyrjqph5FjGN` war seit 04:29 untätig (P3 wartet auf A50-Merge) und wurde in der Registry beendet; das Fenster kann geschlossen werden.
- Wiederaufnahme nach dem Merge per neuem Startprompt; P2-Stand (148 Tests grün) bleibt erhalten.

## P3 umgesetzt (coder, 2026-12-14)

- **UI:** `STATUS_KNOEPFE` in `definitions/app/static/js/detail.js` um `Offen` erweitert (dritter Status-Knopf). Der bestehende Handler schreibt genau einmal, sperrt während des Requests alle Status-Knöpfe und lädt danach neu; `meta.py` setzt `task_status: offen` und `phase: 2 Planung`.
- **Tests:** T5 (Offen aus Klärung und aus Geschlossen: genau eine Schreibaktion, Anzeige/Datei danach offen inkl. Phase; Doppelklick schreibt nur einmal) und T6 (Regression Klarung/Geschlossen schreiben unverändert) in `definitions/app/tests/test_detail.py`. Zusätzlich 403-Pfad für den Offen-Knopf belegt.
- **Nachbarn:** `test_unteraufgabe_ui.py` und `test_schreibschuetzt_ui.py` erwarten jetzt drei Status-Knöpfe.
- **Fokussierter Lauf:** `test_detail`, `test_unteraufgabe_ui`, `test_schreibschuetzt_ui`, `test_sperr_ui`, `test_meta`, `test_api_schreiben` → **332 Tests grün** (kein voller Root-Lauf, kein `verify.sh`).
- **Offen für Master/Documenter:** `README.md`/`docs/startprompt.md` nennen weiterhin nur Klarung/Geschlossen als UI-Status; `wissen/features.md` und Entscheidungslog-Formulierung (R1-Erweiterung) nachziehen.

## Review P3 (2026-12-14)

- **Ampel: FREIGEGEBEN** (reviewer, Session `ses_d8c58b0bdffe0dXKmPBTvzg1W2`, Commit `c33177f`). Keine kritischen Befunde; Codeänderung war nicht erforderlich.
- **Korrektheit bestätigt:** genau eine Schreibaktion `{path, status: "Offen"}`, Sperre aller drei Knöpfe während des Requests, Neuladen nach Erfolg, 403-Pfad fail-loud ohne Zustandswechsel. AK-5/AK-6 erfüllt; die Nachbartests zu Sperre/Schreibschutz bleiben aussagekräftig (0 Knöpfe bei gesperrten Dateien).
- **Behobene Review-Feinheiten:**
  - Kommentar am `urspruenglicherStatus`-Feld auf „A53-403-Pfad" korrigiert (war „T6").
  - 403-Test auf das T5-Schema umbenannt: `test_t5_offen_403_zeigt_fehler_ohne_zustandswechsel`.
  - Offen-Klick-Szenario vereinheitlicht: eine Funktion `_szene_status_klick(status, mit_meldungen)` statt zweier fast identischer Blöcke.
  - `_setze_feld` nutzt eine `lambda` als `re.sub`-Ersatz (keine Backslash-Interpretation im Wert).
  - Knopf-Sperrlisten an `len(ERLAUBTE_STATUS_KNOEPFE)` gekoppelt statt magischer `[True, True, True]`.
  - T5-Einzelklick als Parametrisierung („in Klärung", „abgeschlossen"); Doppelklick prüft zusätzlich die Statusmarke.
- **Nicht geändert (bewusst):** `Offen` bleibt bei jedem UI-Status sichtbar (bestehende Struktur rendert alle `STATUS_KNOEPFE`; `definitions/app/AGENTS.md` nennt bereits Klarung/Geschlossen/Offen).
- **Für PM/Documenter vor Abnahme:**
  1. **Pausiert-Semantik dokumentieren:** Ein Klick auf `Offen` normalisiert auch `task_status: pausiert` auf `offen` + `phase: 2 Planung` (der Pausenvermerk entfällt). Als bewusste Entscheidung im Entscheidungslog zu R1 ergänzen; ein Schutz für „pausiert" gehörte in `meta.py` (P1/P2), nicht in die UI.
  2. **Doku-Drift:** `README.md` (Zeilen 5, 67, 121, 138) und `docs/startprompt.md` (Zeile 29) nennen weiterhin nur Klarung/Geschlossen; `wissen/features.md` und die R1-Formulierung nachziehen. `definitions/README.md` ist im Arbeitsbaum bereits angepasst.
- **Läufe nach den Feinheiten:** `test_detail` 66 grün; fokussiert `test_detail`, `test_unteraufgabe_ui`, `test_schreibschuetzt_ui`, `test_sperr_ui`, `test_meta`, `test_api_schreiben`, `test_liste` → **387 Tests grün**. Kein Root-Lauf, kein `verify.sh`, kein Push.
- **Offen:** Zentrallauf des Masters; danach Abnahme durch die Projektleitung.

## Doku-Nachzug P3 (coder, 2026-12-14)

- **Pausiert-Semantik:** Im Entscheidungslog dokumentiert („A53-P3 – Offen normalisiert auch `pausiert`; Doku nachgezogen"): Ein Klick auf `Offen` setzt auch `task_status: pausiert` auf `offen` + `phase: 2 Planung`; der Pausenvermerk entfällt bewusst. `meta.py` und `detail.js` bleiben unverändert.
- **Doku-Drift:** `README.md`, `docs/startprompt.md`, `wissen/features.md`, `wissen/features/okf-projekt-manager-spa.md`, `wissen/projekt/technische-spec.md`, `wissen/projekt/user-stories/us-5.md` und `wissen/projekt/user-stories/index.md` nennen jetzt `Klarung`/`Geschlossen`/`Offen` als setzbare UI-Status; R1-Formulierung im Entscheidungslog auf den umgesetzten Stand gebracht; Projekt-Log und Aufgaben-Index nachgezogen.
- **Tests:** Keine Codeänderung; fokussierter Lauf nach Doku-Nachzug (siehe Bericht).

# Ergebnisse
- 2026-12-15 (Projektleitung, Chat): **abgenommen.** A53 auf `abgeschlossen` gesetzt, Live-Status geleert; Umsetzung und Nachweise siehe oben (Lauf 4: 2590 passed, `verify.sh` Exit 0).
