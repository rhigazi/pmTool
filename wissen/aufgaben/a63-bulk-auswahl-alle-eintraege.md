---
type: Task
title: "A63: Bulk-Auswahl auf alle Übersichtseinträge erweitern"
description: "Die Mehrfachauswahl der Übersicht (A62) umfasst künftig alle lesbaren, nicht schreibgeschützten Einträge — nicht nur Aufgaben."
task_status: offen
phase: 2 Planung
priority: normal
assigned_to: planner
feature: /features/okf-projekt-manager-spa.md
owner: ai
aktuell: "PM: Aufgabe angenommen – Planung durch planner folgt"
freigabe: true
---
# Ziel
Die Projektleitung soll in der Übersicht beliebige Einträge gebündelt umstatusieren können — nicht nur Aufgaben. Die von A62 bekannte Auswahl mit Aktionsleiste, Zähler und den drei Statusknöpfen `Klarung`, `Geschlossen`, `Offen` bleibt unverändert; lediglich die Auswahlfähigkeit wird von `typ === "Task"` auf alle lesbaren, nicht schreibgeschützten Einträge erweitert.

# Akzeptanzkriterien
- **AK-1 (Auswahl alle Einträge):** Jede lesbare, nicht schreibgeschützte Zeile der Hauptübersicht trägt eine Checkbox — unabhängig von `typ` (Task, Welle, Feature, Plan, Concept, Playbook, Tagesplan, unbekannt). Unlesbare Einträge (`hinweis: "nicht lesbar"`) und Einträge mit `schreibgeschuetzt: true` bleiben ohne Checkbox.
- **AK-2 (Aktionsleiste):** Wie in A62: bei mindestens einer Auswahl erscheint die Leiste mit „N ausgewählt", genau den Statusknöpfen `Klarung`, `Geschlossen`, `Offen` und „Auswahl aufheben"; ohne Auswahl ist sie verborgen.
- **AK-3 (Schreibweg):** Wie in A62: sequenzielle `POST /api/meta` mit `{ path, status }` über den Menschen-Kanal, kein `freigabe`, kein Batch-Endpunkt. Für Einträge ohne `task_status` schreibt der Server weiterhin `status` (bestehende `meta.py`-Semantik, unverändert). Ein Klick verlässt die Übersicht nicht.
- **AK-4 (Erfolg):** Nach Erfolg zeigen die Zeilen den neuen Status, die Auswahl ist geleert, die Leiste verborgen; die Meldung nennt die Anzahl (Singular/Plural) und spricht von „Einträgen" statt „Aufgaben". Filter, Suche und Wellen-Auswahl bleiben erhalten.
- **AK-5 (Fehler/Teilfehler):** Wie in A62: 403/400/409 werden je Eintrag gesammelt, die Meldung trennt „Geändert"/„Nicht geändert" mit Titeln (nie Dateipfaden), fehlgeschlagene Einträge bleiben ausgewählt, es gibt keine falsche Erfolgsmeldung; Busy-Schutz gegen Doppelklick.
- **AK-6 (Keine Regression):** Einzelne Statuswechsel in der Detailansicht, Filter, Suche, Tagesplan-Block und Wellen-Ansicht funktionieren unverändert; kein `innerHTML`, keine neue Abhängigkeit, kein Hash-Navigation-Konflikt durch Klick auf Checkbox/Aktionsknopf.
- **AK-7 (API additiv):** Die Lese-API liefert ein additives Feld `lesbar` in den Listeneinträgen (`/api/overview`, `/api/aufgaben`, `/api/wellen`); bestehende Felder bleiben unverändert. Ein „nicht lesbar"-Zustand wird serverseitig signalisiert, nicht als zweiter Statuswert im JS nachgebildet.

# Testfälle (TDD, erst Testfälle dann Umsetzung)
- **T1 (AK-1):** Gemischte Übersicht mit Task, Welle, Feature, Plan, Concept, unbekanntem Log, schreibgeschütztem Archiv-Log und einem unlesbaren Eintrag → Checkboxen genau auf den lesbaren, nicht geschützten Einträgen; Archiv-Log und unlesbarer Eintrag ohne Checkbox.
- **T2 (AK-2):** Zwei Wellen und ein Feature markieren → Leiste zeigt „3 ausgewählt" mit genau `Klarung`/`Geschlossen`/`Offen`; „Auswahl aufheben" leert Auswahl, setzt Checkboxen zurück und verbirgt die Leiste.
- **T3 (AK-3/AK-4):** Welle + Feature markieren, `Geschlossen` klicken → genau zwei sequenzielle `POST /api/meta` mit `{ path, status: "Geschlossen" }`, kein `freigabe`; beide Zeilen zeigen `Geschlossen`, Auswahl leer, Meldung „2 Einträge auf „Geschlossen" gesetzt.", Hash bleibt `#/uebersicht`.
- **T4 (AK-5):** Ein POST scheitert (z. B. 409 Sperre) → Meldung trennt geänderten und nicht geänderten Eintrag nach Titel, fehlgeschlagener bleibt markiert, keine Erfolgsmeldung.
- **T5 (AK-4):** Aktiver Statusfilter, Suchbegriff und Wellen-Auswahl bleiben nach dem Wechsel erhalten; ein durch den Wechsel ausgeblendeter Eintrag wird aus der Auswahl entfernt.
- **T6 (AK-6):** Detailansicht, Wellen-/Aufgaben-Ansicht und Tagesplan-Block unverändert; Klick auf Checkbox/Aktionsknopf löst keine `#/detail/…`-Navigation aus, Titelklick schon; kein `innerHTML`, keine neue Abhängigkeit.
- **T7 (AK-7):** API-Test: `lesbar: false` genau beim unlesbaren Eintrag, `true` bei allen lesbaren — auch bei Welle, Feature und Plan; alle übrigen Felder unverändert (additiv).
- **UI-Szenario (tester, Moli):** Übersicht mit `Offen`-Filter (wie im Gemeldeten Screenshot: 15 Einträge, davon 0 Tasks) → alle lesbaren Zeilen haben Checkboxen; Welle + Feature markieren, `Geschlossen` klicken, Ergebnis in Liste und nach Reload prüfen; Archiv-Log und unlesbarer Eintrag bleiben ohne Checkbox.

# Kontext
- A62 hat die Auswahl bewusst auf `typ === "Task"` beschränkt (`istAuswahlfaehig` in `definitions/app/static/js/liste.js`, AK-1/AK-2 der A62-Aufgaben-Datei). Die Projektleitung hat am 2026-12-18 ausdrücklich die Erweiterung auf alle Einträge angefordert: Im `Offen`-Filter der laufenden App (`BUNDLE_ROOT=./wissen`) sind 15 Einträge sichtbar, davon **kein** Task — die Bulk-Funktion war dadurch praktisch unsichtbar (Screenshot vom 2026-12-18).
- Diese Aufgabe ersetzt (superseded) die Auswahlregel von A62; A62 bleibt im Übrigen (Schreibweg, Meldungen, Teilfehler, Busy-Schutz) unverändert und umgesetzt. Dokumentation von A62, README, Feature-Übersicht, Projekt-Log und Entscheidungslog sind entsprechend nachzuziehen.
- Server: `meta.setzen` (`definitions/app/meta.py`) akzeptiert bereits jede nicht reservierte `.md`-Datei und schreibt `status`, wenn kein `task_status` im Frontmatter steht. Für Wellen/Features/Plan/Concept/Playbook/Tagesplan/Logs ist daher **keine** Änderung der Schreibregeln nötig; `freigabe` bleibt Menschen-Recht (403).
- Additives Lese-Signal `schreibgeschuetzt` wurde in A62 eingeführt (`overview.py`); `lesbar` folgt demselben Muster. Unlesbare Einträge entstehen in `overview._nicht_lesbarer_eintrag` mit `hinweis: "nicht lesbar"`.

# Fragen an die Projektleitung
Keine. Festgelegte Defaults: (a) ausgeschlossen sind nur `schreibgeschuetzt: true` und unlesbare Einträge; (b) Wellen sind bulk-fähig, ihr `freigabe`-Feld bleibt unverändert und weiterhin nicht über die App setzbar; (c) Erfolgsmeldungen sagen „Einträge", nicht „Aufgaben"; (d) Datei-Sperren (409) bleiben die Barriere auch ohne `X-Session-Id`, der Menschen-Kanal der UI bleibt unblockiert.

# Freigabe
`freigabe: true` — ausdrücklicher Chat-Auftrag der Projektleitung vom 2026-12-18 (Antwort „Auf alle Einträge erweitern" auf die PM-Rückfrage). Die Master-Session trägt die Freigabe hiermit ein und protokolliert sie im Entscheidungslog. Keine Wellen-Zuordnung: die Aufgaben-Freigabe genügt (UND-Regel ohne Welle).
