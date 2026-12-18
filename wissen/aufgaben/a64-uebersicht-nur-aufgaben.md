---
type: Task
title: "A64: Übersicht zeigt nur Aufgaben"
description: "Die Übersichtstabelle listet ausschließlich Aufgaben (type: Task); Wellen, Tagesplan, Technische Spec, User Stories, Features und Dateien ohne Titel (Session-Logs) erscheinen dort nicht mehr."
task_status: offen
phase: 2 Planung
priority: hoch
assigned_to: planner
feature: /features/okf-projekt-manager-spa.md
owner: ai
aktuell: "PM: Aufgabe aus Chat-Auftrag angelegt; Planung folgt"
freigabe: true
---
# Ziel
Die Projektleitung hat im Screenshot der Übersicht (`/api/overview`) Einträge wie „Tagesplan“, „W2“, „W3“, „Technische Spec“ und mehrere Zeilen mit Titel „—“ beanstandet: Die Übersicht zeigt Dinge, die keine Aufgaben sind. Künftig soll die Übersichtstabelle ausschließlich Aufgaben (`type: Task`) anzeigen. Die Ansicht „Aufgaben“ zeigt bereits nur Aufgaben; die Übersicht wird auf denselben fachlichen Umfang eingeschränkt.

# Akzeptanzkriterien
- **AK-1 (Nur Aufgaben):** Die Tabelle der Übersicht zeigt ausschließlich Einträge mit `type: Task`. Wellen, Tagesplan, Technische Spec, User Stories, Features, Plan, Concept, Playbook und unbekannte Dateien ohne Titel (Session-Logs, `master-log.md`, Archiv-Logs) erscheinen nicht mehr in der Übersichtstabelle.
- **AK-2 (Übersicht funktioniert weiter):** Status-/owner-Filter, Suche, Wellen-Filter, Sortierung nach „zuletzt geändert“, Tagesplan-Block und SVG-Diagramm bleiben erhalten und funktionieren mit der eingeschränkten Liste. Die Spalte „Welle“ zeigt weiterhin die Wellen-Titel (nicht Pfade).
- **AK-3 (Begleitblöcke):** „Zuletzt geändert“ und „Offene Rückfragen (Klarung)“ bleiben sichtbar. Der planner legt fest und begründet, ob diese Blöcke weiter alle Einträge oder nur Aufgaben zeigen; Default ist, dass die gesamte Übersicht konsistent nur Aufgaben führt.
- **AK-4 (A62 bleibt, A63 entfällt):** Die Mehrfachauswahl aus A62 funktioniert für Aufgaben unverändert (Checkboxen, Aktionsleiste, Statuswechsel, Teilfehler, Meldungen mit „Aufgaben“). A63 („Bulk-Auswahl auf alle Übersichtseinträge erweitern“) ist durch diese Anforderung überholt und wird verworfen: Die Commits `0c6c039`, `2fae2d1` und `e52ed16` werden zurückgenommen, soweit sie Nicht-Aufgaben auswählbar machen bzw. Texte von „Aufgaben“ auf „Einträge“ umstellen. Kein Rückbau von A62-Funktionalität.
- **AK-5 (Keine Regression):** Die Ansichten „Wellen“, „Aufgaben“, „Projekt“, „Entscheidungen“ und „Feature List“ sowie Detailansicht und Schreibwege bleiben unverändert. Die API `/api/aufgaben` und `/api/wellen` behalten ihre Semantik.
- **AK-6 (Test/Doku):** TDD-Testfälle für die Filterung der Übersicht und die Begleitblöcke; die bestehenden Overview-/UI-Tests werden an die neue Übersichtssemantik angepasst. Doku in Technischer Spec, Feature-Übersicht, README, Projekt-Log und Entscheidungslog nachziehen.

# Kontext
- Der Screenshot vom 2026-12-18 (Chat der Projektleitung) zeigt die Übersicht mit 87 Einträgen, davon nur 63 Tasks: 2 Wellen, Tagesplan, Technische Spec, Plan, Concept, Playbook, 7 User Stories, 3 Features und 7 Dateien ohne Titel (Session-Logs, `master-log.md`, Archiv-Logs).
- Auf die PM-Rückfrage „Was soll die Übersicht künftig anzeigen?“ hat die Projektleitung im Chat ausdrücklich **„Nur Aufgaben (Tasks)“** gewählt.
- Der planner entscheidet über den Ansatz und begründet ihn: Filterung im Server (`overview.liste`/`/api/overview`) oder in der UI (z. B. `list.js` auf `typ === "Task"`), inklusive Auswirkung auf die Begleitblöcke und die Wellen-Titel. Single Source beachten; keine zweite Typenliste im JS, wenn sie sich vermeiden lässt.
- A63 (Commits `0c6c039`, `2fae2d1`, `e52ed16`) war freigegeben und teilweise umgesetzt (P1–P3), aber nicht zur Abnahme geführt; die Aufgabe wird durch A64 ersetzt und gestoppt.

# Fragen an die Projektleitung
Keine. Festgelegter Default: Die Übersichtstabelle zeigt nur `type: Task`; A62 bleibt, A63 wird zurückgenommen; die übrigen Ansichten bleiben unverändert.

# Freigabe
`freigabe: true` — ausdrücklicher Chat-Auftrag der Projektleitung vom 2026-12-18 (Antwort „Nur Aufgaben (Tasks)“ auf die PM-Rückfrage zum Screenshot der Übersicht). Die Master-Session trägt die Freigabe ein und protokolliert sie im Entscheidungslog. Keine Wellen-Zuordnung: die Aufgaben-Freigabe genügt (UND-Regel ohne Welle).
