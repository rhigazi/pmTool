---
okf_version: "0.2"
---

# Wissensdatenbank — Überblick

Einstiegspunkt für den Projektmanager. Zu Session-Beginn diese Datei und die verlinkten Übersichten lesen — nicht den gesamten Code.

# Projekt

* [Projektkonzept](projekt/konzept.md) - Ziel, Vision und Rahmenbedingungen des Projekts
* [Technische Spec](projekt/technische-spec.md) - Architektur, Technologien, Datenmodell und Schnittstellen
* [User Stories](projekt/user-stories/index.md) - Vom Projektmanager aus den Anforderungen abgeleitete User Stories
* [Phasen & Zuständigkeiten](projekt/phasen.md) - Pipeline, Rollen, TDD-Regeln und Formate
* [Planung](projekt/planung.md) - TDD-Aufgabenplan des planners mit Reihenfolge und Parallelisierung
* [Übergabeprotokoll](../docs/uebergabeprotokoll.md) - Gesamtstand zum Sitzungswechsel, offene Punkte, Umgebungs-Wiederherstellung

# Struktur

* [Wellen](wellen/index.md) - Projekt-Wellen (Waves) mit Status, owner und verlinkten Aufgaben

# Steuerung

* [Features-Überblick](features.md) - Was ist umgesetzt, was ist offen, mit Verweis auf zugehörige Aufgaben
* [Entscheidungslog](entscheidungen/log.md) - Alle Projektentscheidungen mit Begründung
* [Aufgaben](aufgaben/index.md) - Offene, laufende und abgeschlossene Aufgaben für die Subagenten

# Suche

* **QMD** — gezielte Suche im Bundle über `python3 tools/qmd_wissen.py` (Skill `qmd-wissenssuche`); erst suchen, dann nur die Treffer lesen. Ohne QMD: `rg -n "<begriff>" wissen/`.

# Historie

* [Projekt-Log](log.md) - Chronik der Änderungen an der Wissensdatenbank (neueste zuerst)
