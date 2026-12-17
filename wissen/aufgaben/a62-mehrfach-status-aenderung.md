---
type: Task
title: "A62: Mehrere Aufgaben in der Übersicht auf einmal umstatusieren"
description: "In der Übersichtsliste mehrere Aufgaben auswählen und ihren Status gebündelt ändern (z. B. Klarung → Geschlossen oder Offen), ohne die Liste zu verlassen."
task_status: offen
phase: 2 Planung
priority: normal
assigned_to: planner
feature: /features/okf-projekt-manager-spa.md
owner: ai
aktuell: "PM: Aufgabe angelegt – Planung durch planner folgt"
freigabe: false
---
# Ziel
Die Projektleitung soll in der Übersichtsliste mehrere Aufgaben auf einmal markieren und für alle ausgewählten Aufgaben den Status wechseln können — ohne jede Aufgabe einzeln zu öffnen und ohne die Liste zu verlassen. Die Statusaktionen entsprechen der Detailansicht: `Klarung`, `Geschlossen` und `Offen`.
# Akzeptanzkriterien
- **AK-1 (Mehrfachauswahl):** Jede Aufgabenzeile der Übersicht hat eine Checkbox; mehrere Aufgaben lassen sich markieren, die Auswahl ist als Anzahl sichtbar und aufhebbar. Wellen und schreibgeschützte Einträge erhalten keine ausführbare Statusauswahl.
- **AK-2 (Aktionsleiste):** Sobald mindestens eine Aufgabe ausgewählt ist, erscheint eine Aktionsleiste mit den Statusaktionen `Klarung`, `Geschlossen` und `Offen`.
- **AK-3 (Statuswechsel ohne Listenwechsel):** Ein Klick auf eine Statusaktion setzt den Status aller ausgewählten Aufgaben über den bestehenden Menschen-Kanal (kein KI-Freigabe-Weg) und aktualisiert die Liste direkt — kein Seitenwechsel, kein Verlassen der Übersicht.
- **AK-4 (Zustand nach Erfolg):** Nach erfolgreichem Wechsel zeigen die betroffenen Zeilen den neuen Status; die Auswahl wird geleert und eine Erfolgsmeldung nennt die Anzahl der geänderten Aufgaben.
- **AK-5 (Filter/Suche bleiben erhalten):** Aktive Filter, Suche und Wellen-Auswahl bleiben nach dem Statuswechsel unverändert wirksam.
- **AK-6 (Schutz und Fehler):** Schreibschutz (reservierte Dateien/Archiv, Server-403), Datei-Sperren und ungültige Ziele werden respektiert. Bei Fehlern oder Teilfehlern bleibt die Liste stehen; die Meldung benennt klar, welche Aufgaben geändert bzw. nicht geändert wurden — keine falsche Erfolgsmeldung.
- **AK-7 (Keine Regression):** Einzelne Statuswechsel in der Detailansicht, Filter, Suche, Tagesplan-Block und Wellen-Ansicht funktionieren unverändert. Keine neue Abhängigkeit, kein `innerHTML`.
# Testfälle (TDD)
- **T1 (Mehrfach):** Zwei Aufgaben im Status `Klarung` markieren → `Geschlossen` wählen → beide Zeilen zeigen `Geschlossen`, Auswahl ist geleert, Erfolgsmeldung mit Anzahl 2.
- **T2 (Einzel/Rückweg):** Eine ausgewählte Aufgabe → `Offen` → Status in der Liste auf `Offen`, weiterhin in der Übersicht.
- **T3 (Auswahl leer):** Ohne Auswahl sind die Statusaktionen nicht ausführbar/ausgeblendet.
- **T4 (Filter/Suche):** Mit aktivem Statusfilter bzw. Suchbegriff bleibt die Ansicht nach dem Wechsel konsistent; Auswahl und Aktion verändern den Filter nicht.
- **T5 (Schutz):** Schreibgeschützte Einträge oder Wellen werden nicht bulk geändert; ein Server-403 wird nicht als Erfolg angezeigt.
- **T6 (Teilfehler):** Scheitert eine von zwei Änderungen (z. B. gesperrt/nicht schreibbar), bleibt die Liste stehen und die Meldung unterscheidet erfolgreiche und fehlgeschlagene Aufgabe.
- **UI-Szenario (tester, Moli):** In der laufenden App mehrere Aufgaben markieren, Status auf `Geschlossen` und danach auf `Offen` setzen, ohne die Seite zu verlassen; Ergebnis in der Liste und nach Reload prüfen.
# Kontext
- Bisher ist der Statuswechsel nur in der Detailansicht über die Knöpfe `Klarung`, `Geschlossen`, `Offen` möglich (`definitions/app/static/js/detail.js`, `STATUS_KNOEPFE`); die Übersicht (`definitions/app/static/js/liste.js`) kennt Filter, Suche, Wellen-Filter und Tagesplan-Block, aber keine Mehrfachauswahl.
- Schreibweg ist der Menschen-Kanal `POST /api/meta` (`definitions/app/server.py`, `meta.py`, `status.py`); Schreibschutz und Sperren gelten auch dort.
- Annahme für die Planung: Nur Aufgaben sind bulk-fähig (keine Wellen); Statuswerte wie in der Detailansicht. Ob die Umsetzung einen Batch-Endpunkt braucht oder die bestehenden Aufrufe je Datei nutzt, entscheidet der `planner` anhand der Fehler-/Teilfehler-Semantik.
# Betroffene Dateien
`definitions/app/static/js/liste.js`, `definitions/app/static/js/detail.js` (gemeinsame Statuslogik ggf. extrahieren), `definitions/app/static/js/api.js`/`app.js` (falls nötig), `definitions/app/static/style.css`, `definitions/app/server.py`/`meta.py` (nur falls Batch-Endpunkt), `definitions/app/tests/` (DOM-/API-/E2E-Tests), `README.md` (Funktionen), `wissen/features/okf-projekt-manager-spa.md`, `wissen/log.md`.
# Ergebnisse
- 2026-12-17 (PM): Aufgabe von der Projektleitung im Chat beauftragt („Status von mehreren Aufgaben auf einmal ohne die Liste zu verlassen ändern, z. B. von Klärung auf geschlossen und so weiter"). Als **A62** angenommen: Kennung im Titel, Datei `a62-mehrfach-status-aenderung.md`, Index-Eintrag, `task_status: offen`, `phase: 2 Planung`, `freigabe: false` (fail-closed). Nächster Schritt: `planner`-Feinplanung nach TDD; Umsetzung erst nach `freigabe: true`.
