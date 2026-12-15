---
type: Task
title: "A61: Tagesplan-Abhängigkeitsdiagramm (SVG)"
description: "Die Abhängigkeiten und die Reihenfolge des Tagesplans automatisch als SVG-Diagramm in der App-Übersicht darstellen — ohne neue Abhängigkeit, rein lesend."
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: normal
assigned_to: coder
feature: /features/session-kommunikation.md
owner: ai
aktuell: ""
freigabe: true
---
# Ziel
Der Tagesplan soll seine Abhängigkeiten nicht nur als Tabelle im Markerformat zeigen, sondern in der Übersicht visuell: welcher Schritt hängt von welchem ab, was läuft parallel und welcher Schritt ist als Nächstes dran.

# Akzeptanzkriterien
- `overview.tagesplan_block()` liefert zusätzlich die Schritte mit `nr`, `schritt`, `status`, `abhaengig_von`, `parallel_mit`, `rolle`, `gate` (additiv).
- Die Übersicht rendert ein SVG-Diagramm mit Knoten je Schritt (Statusfarbe, nächster Schritt hervorgehoben), Pfeilkanten für `abhängig von` und gestrichelten Linien für `parallel mit`.
- Keine neue Abhängigkeit, kein `innerHTML`; SVG wird per `createElementNS` aufgebaut.
- Bestehender kompakter Textblock bleibt erhalten; fehlt der Plan oder fehlen Schritte, bleibt die Übersicht intakt.

# Ergebnisse
- 2026-12-15 (PM, Chat-Auftrag der Projektleitung „mach svg"): SVG-Abhängigkeitsdiagramm in der Übersicht umgesetzt. Backend `definitions/app/overview.py` liefert die Schritte im `tagesplan`-Block; Frontend `definitions/app/static/js/liste.js` zeichnet Knoten/Ebenen nach Abhängigkeitstiefe, Pfeilkanten, parallele Linien und Highlight für den nächsten Schritt; Styles in `definitions/app/static/style.css`; Mini-DOM um `createElementNS` erweitert.
- Tests: `test_uebersicht_tagesplan.py` + `test_overview.py` **26 passed**, inklusive SVG-Namespace, Kanten, Parallel-Linien und Nächstes-Highlight; Live-App per Moli geprüft (10 Knoten, 10 Abhängigkeitskanten, 5 Parallel-Linien).
- 2026-12-15 (Projektleitung, Chat): **abgenommen** („passt, hier brauchen wir nichts zu machen“). A61 auf `abgeschlossen` gesetzt, Live-Status geleert.
