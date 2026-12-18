---
type: Task
title: "A63: Bulk-Auswahl auf alle Übersichtseinträge erweitern"
description: "Die Mehrfachauswahl der Übersicht (A62) umfasst künftig alle lesbaren, nicht schreibgeschützten Einträge — nicht nur Aufgaben."
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: normal
assigned_to: coder
feature: /features/okf-projekt-manager-spa.md
owner: ai
aktuell: ""
freigabe: true
---
> **Hinweis (PM, 2026-12-18):** Durch [A64](/aufgaben/a64-uebersicht-nur-aufgaben.md) („Übersicht nur Aufgaben") ersetzt und **abgeschlossen (verworfen)**. Die Projektleitung hat entschieden, dass die Übersicht künftig nur `type: Task` anzeigt; A63 ist damit gegenstandslos. Die Umsetzung wurde in A64 zurückgenommen (`19b2930`, `4b2d75d`, `123c5d3`); keine weitere Umsetzung, keine weiteren Commits.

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


# Planung

## Ansatzentscheidung: additives Server-Signal `lesbar` und Auswahlregel im Frontend

Die Erweiterung baut auf A62 auf und ändert nur die Auswahlfähigkeit sowie die Meldungstexte; Schreibweg (sequenzielle `POST /api/meta` mit `{ path, status }`, kein Batch-Endpunkt), Aktionsleiste, Busy-Schutz und Teilfehler-Semantik bleiben unverändert.

- **Additives Server-Feld `lesbar` statt Stringvergleich im JS:** `overview.liste` liefert je Listeneintrag ein boolesches `lesbar`, analog zu `schreibgeschuetzt` (A62 P1). `_eintrag` setzt `lesbar: true`; `_nicht_lesbarer_eintrag` setzt `lesbar: false`. Da `/api/overview`, `/api/aufgaben` und `/api/wellen` alle über `overview.liste` laufen, gilt das Signal einheitlich in allen drei Listen. Ein Vergleich auf `hinweis === "nicht lesbar"` im JS wäre an einen Anzeigetext gekoppelt, der sich ändern oder übersetzt werden kann; außerdem bliebe unklar, ob ein beliebiger anderer `hinweis` (z. B. bei abweichendem Status) die Zeile sperrt. Das Server-Signal folgt demselben Muster wie `schreibgeschuetzt` (Single Source im Server, UI folgt dem Signal) und bleibt additiv: bestehende Felder inklusive `hinweis: "nicht lesbar"` und `schreibgeschuetzt` bleiben unverändert.
- **Auswahlbedingung:** `istAuswahlfaehig(eintrag)` wird zu `eintrag?.lesbar !== false && eintrag?.schreibgeschuetzt !== true`. `!== false` (statt `=== true`) bleibt rückwärtskompatibel für Antworten/Fixtures ohne das neue Feld und ändert nichts an A62-Tests, die `schreibgeschuetzt` fehlt; der Server-403 bleibt die zweite, fail-closed Barriere. `schreibgeschuetzt: true` schließt Archiv-/Symlink-Einträge aus, `lesbar: false` unlesbare Einträge; unabhängig von `typ` sind damit Task, Welle, Feature, Plan, Concept, Playbook, Tagesplan und unbekannte Logs auswählbar.
- **Keine Änderung an `meta.py`-Schreibregeln:** `meta.setzen` nimmt bereits jede nicht reservierte `.md`-Datei an, schreibt `task_status` nur bei vorhandenem `task_status` und sonst `status`; `freigabe` bleibt Menschen-Recht (403). Wellen/Features/Pläne/Logs werden daher ohne Server-Schreibänderung über denselben Menschen-Kanal umstatusiert. `meta.py`, `server.py` und `freigabe.py` bleiben unberührt.
- **Meldungen auf „Eintrag/Einträge":** Da die Auswahl typübergreifend ist, lautet die Erfolgsmeldung „1 Eintrag auf „Offen“ gesetzt.“ bzw. „N Einträge auf „Geschlossen“ gesetzt.“ und die Fehlermeldung bei Totalausfall „Kein Eintrag geändert. Nicht geändert (N): …“. Auch das `aria-label` der Checkbox wird neutral „Eintrag <Titel> auswählen“. „Aufgaben“ wäre für Welle/Feature/Plan/Log fachlich falsch.
- **Zeilenklick-Schutz `INTERAKTIVE_ZIELE` beibehalten:** `app.js` enthält bereits `INTERAKTIVE_ZIELE = "a, button, input, label, select, textarea"`; Checkboxen, Statusknöpfe und „Auswahl aufheben“ liegen darin, sodass Klicks keine `#/detail/…`-Navigation auslösen, während Titel-/Zeilenklick weiterhin das Detail öffnet. Es ist keine Änderung an `app.js` nötig; T6/P2-T6 sichern die Konstante und das Verhalten ab.

## UI-Aufbau und Auswahlregel

- **Nur Hauptübersicht:** Checkboxen (`input[type=checkbox].auswahl`, `data-path`) und Aktionsleiste erscheinen weiterhin ausschließlich in `#tabelle` der Ansicht `uebersicht` (`basis === "uebersicht"`), nicht in Wellen-/Aufgabenliste, „Zuletzt geändert“ oder Rückfragen-Block.
- **Auswahlregel:** `istAuswahlfaehig(eintrag)` = `eintrag?.lesbar !== false && eintrag?.schreibgeschuetzt !== true`. Checkbox-`aria-label`: `Eintrag ${eintrag?.titel || KEINE_ANGABE} auswählen`. Keine Änderung der Spalten/Kopfzeilen, kein neues CSS erforderlich (vorhandene Klassen `auswahl-leiste`, `auswahl-anzahl`, `auswahl-status`, `auswahl-aufheben`, `input.auswahl` bleiben).
- **Aktionsleiste und Auswahlzustand:** Wie A62; `#uebersicht-auswahl` bleibt bei leerer Auswahl `hidden`, zeigt „N ausgewählt“, genau `Klarung`, `Geschlossen`, `Offen` (aus `STATUS_KNOEPFE`) und „Auswahl aufheben“. `bereinigeAuswahl` nutzt weiterhin `istAuswahlfaehig` und entfernt ausgeblendete oder nicht mehr auswahlfähige Pfade bei Filter-/Such-/Wellenwechsel.
- **Schreibweg unverändert:** `setzeStatusFuerAuswahl(status)` sortiert die Pfade und sendet je Eintrag sequenziell `postJsonLeise("/api/meta", { path, status })` — kein `freigabe`, kein Batch-Endpunkt. Nach Erfolg Neu-Laden über `ladeListe("uebersicht")` unter Erhalt der DOM-Werte von Statusfilter, Suchfeld und Wellen-Auswahl; kein Hash-Wechsel. Bei Teilfehler bleiben nur die fehlgeschlagenen Pfade ausgewählt.
- **Meldungstexte:** `erfolgsMeldung`: Singular `1 Eintrag auf „<Status>“ gesetzt.`, Plural `${anzahl} Einträge auf „<Status>“ gesetzt.`; `fehlerMeldung`: bei 0 geänderten `Kein Eintrag geändert.` sonst `Geändert (m): „Titel …“. Nicht geändert (k): „Titel …“.` (Titel, nie Dateipfade). Kommentare/Docstrings in `liste.js` von „Aufgaben“ auf „auswahlfähige Einträge“ angleichen.
- **Sonst unverändert:** `app.js` (inkl. `INTERAKTIVE_ZIELE`), `detail.js`, `api.js`, `status_aktionen.js`, `server.py`, `meta.py` bleiben ohne Codeänderung; kein `innerHTML`, keine neue Abhängigkeit.

## Pakete (TDD: erst Testfälle, dann Umsetzung)

### Paket P1 – Server-Signal `lesbar` in den Listeneinträgen
- **Priorität:** hoch
- **Abhängigkeiten/Konflikt:** keine; kann parallel zu P2 laufen (P2 testet mit Fetch-Stab, nutzt aber denselben Feldnamen). Keine Dateiüberschneidung mit P2–P5.
- **Betroffene Dateien:** `definitions/app/overview.py`, neue `definitions/app/tests/test_lesbar_server.py`
- **Ziel:** `/api/overview`, `/api/aufgaben`, `/api/wellen` liefern je Listeneintrag ein boolesches `lesbar`: `_eintrag` setzt `True`, `_nicht_lesbarer_eintrag` setzt `False`. Bestehende Felder (`hinweis`, `schreibgeschuetzt`, `typ`, `titel`, `status`, `owner`, `zuletzt_geaendert`, …), Sortierung und Reserviert-Filterung bleiben unverändert; Docstrings ergänzen `lesbar` analog zu `schreibgeschuetzt`. `meta.py`/`server.py` bleiben unberührt.
- **Testfälle (TDD):**
  - **P1-T1 (AK-7/T7):** Gemischtes tmp-Bundle mit Task, Welle, Feature, Plan, Concept, Playbook, Tagesplan, unbekanntem `.md`-Log, lesbarem Archiv-Log und unlesbarem Eintrag: `/api/overview` liefert `lesbar: true` bei allen lesbaren Einträgen (inklusive Welle, Feature, Plan, Concept, Playbook, Tagesplan, unbekanntem Log, Archiv-Log) und `lesbar: false` genau beim unlesbaren Eintrag.
  - **P1-T2 (AK-7/T7):** `/api/aufgaben` und `/api/wellen` tragen dasselbe Signal: Aufgabe `lesbar: true`, unlesbare Aufgabe `lesbar: false`, Welle `lesbar: true`; die Einträge entsprechen dem jeweiligen Ausschnitt aus `/api/overview`.
  - **P1-T3 (AK-7/T7, additiv):** Unlesbarer Eintrag behält `hinweis: "nicht lesbar"`, `typ: "unbekannt"` und `schreibgeschuetzt` und erhält zusätzlich `lesbar: false`; lesbares Archiv-Log hat `schreibgeschuetzt: true` und `lesbar: true`; bestehende Listenverträge (Pflichtfelder, reservierte Namen fehlen, Sortierung) bleiben unverändert; genau das additive Feld `lesbar` kommt hinzu.
  - **P1-T4 (AK-7/T7):** Beide Wege zu `_nicht_lesbarer_eintrag` (ungültige UTF-8-Datei und defektes Frontmatter) liefern `lesbar: false`, ohne die Übersicht scheitern zu lassen; `overview.liste` wirft keine Exception.
- **AK-Bezug:** AK-7, T7; Grundlage für AK-1.

### Paket P2 – Auswahlregel in `liste.js` auf alle lesbaren, nicht geschützten Einträge umstellen
- **Priorität:** hoch
- **Abhängigkeiten/Konflikt:** fachlich P1 (`lesbar`-Vertrag); Unit-Tests mit Fetch-Stab unabhängig von P1 lauffähig, Start parallel zu P1 möglich. **Konflikt mit P3 und P4** (beide `liste.js` und `test_mehrfach_status_ui.py`) → nicht parallel vergeben; Reihenfolge P2 → P3 → P4.
- **Betroffene Dateien:** `definitions/app/static/js/liste.js`, `definitions/app/tests/test_mehrfach_status_ui.py`
- **Ziel:** `istAuswahlfaehig` auf `eintrag?.lesbar !== false && eintrag?.schreibgeschuetzt !== true` umstellen; `aria-label` auf „Eintrag <Titel> auswählen“; Kommentare in `liste.js` an typübergreifende Auswahl anpassen. A62-Test-Fixtures in `test_mehrfach_status_ui.py` um `lesbar: true` ergänzen (unlesbarer Eintrag `lesbar: false` + `hinweis: "nicht lesbar"`); A62-Erwartungen an die neue Checkbox auf der Welle anpassen. Keine Änderung an `app.js`, `style.css`, `detail.js`, `api.js` oder `status_aktionen.js`.
- **Testfälle (TDD):**
  - **P2-T1 (AK-1/T1):** Gemischte Übersicht mit Task, Welle, Feature, Plan, Concept, Playbook, Tagesplan, unbekanntem Log, schreibgeschütztem Archiv-Log (`lesbar: true`, `schreibgeschuetzt: true`) und unlesbarem Eintrag (`lesbar: false`, `hinweis: "nicht lesbar"`) → Checkboxen genau auf allen lesbaren, nicht geschützten Zeilen (alle Typen außer Archiv-Log und unlesbar); Archiv-Log und unlesbarer Eintrag ohne Checkbox; alle Zeilen werden weiterhin gerendert.
  - **P2-T2 (AK-1/T1):** Grenzfälle: `lesbar: false` ohne `schreibgeschuetzt`-Feld → keine Checkbox; `lesbar: true` mit `schreibgeschuetzt: true` → keine Checkbox; fehlendes `lesbar` und nicht geschützt → Checkbox (Default `!== false`); `lesbar: true` ohne `schreibgeschuetzt` → Checkbox.
  - **P2-T3 (AK-1):** Jede auswahlfähige Zeile (Task, Welle, Feature, Plan, …) trägt genau eine Checkbox `.auswahl` mit `data-path` und `aria-label` `Eintrag <Titel> auswählen`; Fallback bei leerem Titel nutzt `KEINE_ANGABE`.
  - **P2-T4 (AK-2/T2):** Zwei Wellen und ein Feature markieren → Aktionsleiste sichtbar mit „3 ausgewählt“ und genau den Statusknöpfen `Klarung`, `Geschlossen`, `Offen` sowie „Auswahl aufheben“; vor Auswahl ist die Leiste verborgen; „Auswahl aufheben“ leert Auswahl, setzt alle Checkboxen auf `false` und verbirgt die Leiste.
  - **P2-T5 (AK-6/T6):** Nur Hauptübersicht: Wellen-/Aufgaben-Ansicht, „Zuletzt geändert“ und Rückfragen-Block enthalten keine Checkboxen und keine Aktionsleiste; Spaltenköpfe der Übersicht bleiben `["Titel", "Welle", "Status", "owner", "zuletzt geändert"]` (A62 P4-T4 bleibt angepasst grün).
  - **P2-T6 (AK-6/T6):** `INTERAKTIVE_ZIELE` in `app.js` bleibt exakt `["a", "button", "input", "label", "select", "textarea"]`; Klick auf Checkbox oder Aktionsknopf in einer Zeile löst keine `#/detail/…`-Navigation aus, Klick auf den Titel/Zeileninhalt setzt weiterhin `#/detail/<pfad>`; `liste.js`/`app.js` ohne `innerHTML` oder neue Abhängigkeit; vorhandene CSS-Klassen unverändert.
  - **P2-T7 (AK-1/AK-7):** Ein lesbarer Eintrag mit anderem `hinweis`-Text (nicht `"nicht lesbar"`) bleibt auswählbar; `lesbar: false` ohne `hinweis` ist ausgeschlossen; statischer Test: `liste.js` vergleicht `hinweis` nicht mit `"nicht lesbar"`.
  - **P2-T8 (AK-1/T1, A62-Angleichung):** Fixture-Update in `test_mehrfach_status_ui.py`: `OVERVIEW`-Einträge tragen `lesbar: true`, `kaputt.md` `lesbar: false` + `hinweis: "nicht lesbar"`; **A62 P4-T1** (`test_p4_t1_checkboxen_nur_fuer_auswahlfaehige_aufgaben`) erwartet nun Checkboxen auf `aufgaben/a1.md`, `aufgaben/a2.md` und `wellen/w1.md` (Archiv-Aufgabe und `kaputt.md` ohne); P4-T1-Zusatz „ohne `schreibgeschuetzt`-Feld“ bleibt auswählbar; P4-T3- und P5-`boxen()`-Erwartungen enthalten zusätzlich die Wellen-Checkbox.
- **AK-Bezug:** AK-1, AK-2, AK-6 (UI-Schutz unverändert), AK-7 (kein Stringvergleich), T1, T2, T6 (UI-Teil).

### Paket P3 – Meldungen „Eintrag/Einträge“ und Schreibflüsse mit gemischten Typen
- **Priorität:** hoch
- **Abhängigkeiten/Konflikt:** benötigt P2; **Konflikt mit P2 und P4** (gemeinsame Dateien `liste.js`, `test_mehrfach_status_ui.py`) → zwingend nach P2, nicht parallel zu P2/P4.
- **Betroffene Dateien:** `definitions/app/static/js/liste.js`, `definitions/app/tests/test_mehrfach_status_ui.py`
- **Ziel:** Meldungstexte auf „Eintrag/Einträge“ umstellen (`erfolgsMeldung`, `fehlerMeldung`, Kommentare) und die bestehenden A62-Schreib-/Fehler-/Filtertests auf typübergreifende Auswahl und neue Texte anpassen/erweitern. Schreibweg (`postJsonLeise("/api/meta", { path, status })`, sequenziell, kein `freigabe`), Busy-Schutz und Teilfehler-Logik bleiben inhaltlich unverändert; `meta.py`/`server.py` werden nicht geändert.
- **Testfälle (TDD):**
  - **P3-T1 (AK-3/AK-4/T3):** Welle + Feature markieren, `Geschlossen` klicken → genau zwei sequenzielle `POST /api/meta` mit `{ path, status: "Geschlossen" }` (sortierte Pfade), kein `freigabe`-Feld; beide Zeilen zeigen `Geschlossen`, Auswahl geleert, Leiste verborgen, `#meldung` enthält „2 Einträge auf „Geschlossen“ gesetzt.“, `#fehler` leer, Hash bleibt `#/uebersicht`.
  - **P3-T2 (AK-4/T3):** Einzelner Eintrag (z. B. Welle) markieren, `Offen` klicken → genau ein POST, Zeile zeigt `Offen`, Erfolgsmeldung „1 Eintrag auf „Offen“ gesetzt.“ (Singular), Leiste verborgen, Hash unverändert (A62 P5-T2 entsprechend angepasst).
  - **P3-T3 (AK-5/T4):** Teilfehler: zwei Einträge (Welle + Feature), erster POST 200, zweiter 409 → beide POSTs werden versucht; Neuladen zeigt die erste Änderung; `#meldung` bleibt verborgen; `#fehler` trennt „Geändert (1): „<Titel 1>““ und „Nicht geändert (1): „<Titel 2>““ ohne Server-Fehlertext und ohne Dateipfade; nur der fehlgeschlagene Eintrag bleibt markiert („1 ausgewählt“). Alle 403 → `#meldung` leer, `#fehler` lautet „Kein Eintrag geändert. Nicht geändert (2): „<Titel 1>“, „<Titel 2>“.“, beide bleiben markiert, Status unverändert (A62 P5-T4/P5-T5 angepasst).
  - **P3-T4 (AK-4/T5):** Aktiver Statusfilter (`Offen`), Suchbegriff und Wellen-Auswahl bleiben nach dem Statuswechsel erhalten (DOM-Werte und wirksame Filterung unverändert, kein Hash-Wechsel); ein durch den Wechsel ausgeblendeter Eintrag wird aus der Auswahl entfernt (Teilfehler-Setup: geänderter Eintrag verschwindet durch `Offen`-Filter, fehlgeschlagener sichtbarer bleibt markiert) → Zähler zeigt nur den verbleibenden sichtbaren Pfad, geänderter ausgeblendeter Pfad ist nicht im Auswahl-Set; bestehender A62-P5-T3-Test bleibt grün.
  - **P3-T5 (AK-5/AK-6):** Busy-Schutz und Fehlerquellen (A62 P5-T6/P5-T7 angepasst): Doppel-/Parallelklick erzeugt je Eintrag nur einen POST, Checkboxen/Knöpfe sind währenddessen `disabled` und danach bedienbar; `postJsonLeise` schreibt nicht ins globale `#fehler`; ein Neulade-Fehler nach erfolgreichem Schreiben meldet ausschließlich `NEULADE_FEHLER` ohne Erfolgsmeldung.
  - **P3-T6 (AK-4/AK-6, Testtexte):** Alle bestehenden Schreib-/Meldungs-Assertions aus A62 sind auf „Eintrag/Einträge“ umgestellt: keine Erfolgs-/Fehlermeldung enthält mehr „Aufgabe“/„Aufgaben“; `boxen()`-Listen enthalten die Wellen-Checkbox (`P4-T3`, `P5-T1/T2/T4/T5/T6` u. a.); Kommentare/Tests beginnen ggf. mit „Einträge“ formuliert; `detail.js`-Test (P5-T8) bleibt unverändert grün.
- **AK-Bezug:** AK-3, AK-4, AK-5, AK-6 (Busy/Neulade), T3, T4, T5.

### Paket P4 – Regressionen T6 und Bestätigung der unveränderten Server-Schreibregeln
- **Priorität:** mittel
- **Abhängigkeiten/Konflikt:** benötigt P1 und P3 (grün); **Konflikt mit P2/P3** bei `test_mehrfach_status_ui.py` → danach. `test_suche.py` und `test_welle_spalte.py` werden nur als Regression ausgeführt und nicht geändert; falls dort ein echter Fehler auftritt, entscheidet der PM über Rücklauf statt paralleler Parallel-Änderung. Keine Produktdatei wird in P4 geändert.
- **Betroffene Dateien:** `definitions/app/tests/test_mehrfach_status_ui.py` (nur Regression/Ergänzung falls nötig), `definitions/app/tests/test_meta.py` (ergänzender Regressionstest), `definitions/app/tests/test_suche.py` und `definitions/app/tests/test_welle_spalte.py` (nur ausführen, keine Änderung)
- **Ziel:** T6-Regressionszusicherung (Detail, Wellen-/Aufgaben-Ansicht, Tagesplan, Zeilenklick, kein `innerHTML`/keine neue Abhängigkeit) und Bestätigung, dass `meta.py` für Welle/Feature/Plan ohne `task_status` bereits `status` schreibt und `freigabe` weiterhin 403 bleibt — ohne Änderung an `meta.py`.
- **Testfälle (TDD):**
  - **P4-T1 (AK-6/T6):** Detailansicht unverändert: `detail.js` nutzt weiterhin `postJson("/api/meta")` und die gemeinsamen `STATUS_KNOEPFE`, einzelner Statuswechsel ändert nur den Ziel-Eintrag; Wellen-/Aufgaben-Ansicht enthalten keine `.auswahl`/`.auswahl-status`/Aktionsleiste; Tagesplan-Block bleibt in der Übersicht sichtbar (`test_uebersicht_tagesplan.py`); nach Reload öffnet Titel-/Zeilenklick weiterhin das Detail, Checkbox-/Aktionsknopf-Klick nicht; kein `innerHTML`, keine neue Abhängigkeit.
  - **P4-T2 (AK-6/T6):** Regressionspaket grün: `python3 -m pytest definitions/app/tests/test_mehrfach_status_ui.py definitions/app/tests/test_lesbar_server.py definitions/app/tests/test_schreibschuetzt_server.py definitions/app/tests/test_detail.py definitions/app/tests/test_suche.py definitions/app/tests/test_welle_spalte.py definitions/app/tests/test_uebersicht_tagesplan.py definitions/app/tests/test_static.py -q`; explizit sind `test_suche.py` und `test_welle_spalte.py` unverändert grün (keine neuen `/api/…`-Endpunkte in `liste.js`).
  - **P4-T3 (AK-3/AK-7/T3, Server-Schreibregression):** In `test_meta.py` ergänzter API-Test: `POST /api/meta` mit `{ path, status: "Geschlossen" }` auf Welle, Feature und Plan (ohne `task_status`) schreibt `status: Geschlossen` und lässt `task_status` weg; bei Task (mit `task_status`) wird `task_status: abgeschlossen` geschrieben; ein `freigabe`-Feld im Payload liefert 403 und die Datei bleibt unverändert. `meta.py` bleibt ohne Diff (keine Änderung an Schreibregeln).
- **AK-Bezug:** AK-3 (Servernachweis), AK-6, T3 (Server-Seite), T6.

### Paket P5 – Dokumentation und OKF-Pflege
- **Priorität:** niedrig
- **Abhängigkeiten/Konflikt:** nach grünem P4; keine Code-/Dateiüberschneidung mit P1–P4.
- **Betroffene Dateien:** `README.md`, `wissen/features/okf-projekt-manager-spa.md`, `wissen/log.md`, `wissen/entscheidungen/log.md` (sowie ggf. A62-Verweis gemäß PM-Vorgabe; keine Code-/Teständerung)
- **Ziel:** Doku an die erweiterte Auswahlregel anpassen: Auswahl umfasst alle lesbaren, nicht schreibgeschützten Übersichtseinträge; additives Listenfeld `lesbar`; A62-Aussage „nur Aufgaben auswählbar“ als superseded kennzeichnen; Entscheidung „additives `lesbar`-Signal statt Stringvergleich“ und „unveränderte `meta.py`-Schreibregeln“ im Entscheidungslog festhalten.
- **Testfälle (TDD/Doku-Prüfung):** Textbeleg in README/Feature/Log/Entscheidungslog vorhanden; keine veraltete Aussage „nur Aufgaben“/„nur `typ === Task` auswählbar“; Beschreibung von `lesbar` analog `schreibgeschuetzt`; Links/Überschriften konsistent; keine Code-/Teständerung.
- **AK-Bezug:** Nachvollziehbarkeit AK-1/AK-7, Ablösung der A62-Auswahlregel.

## Zuordnung der Aufgabe-Testfälle T1–T7

- **T1 (AK-1):** P1-T1/T2 + P2-T1/T2/T3/T8.
- **T2 (AK-2):** P2-T4.
- **T3 (AK-3/AK-4):** P3-T1/T2 (Server-Seite zusätzlich P4-T3).
- **T4 (AK-5):** P3-T3.
- **T5 (AK-4):** P3-T4 (Auswahlbereinigung bei Filterwechsel zusätzlich P2/P4-T3).
- **T6 (AK-6):** P2-T5/T6 + P3-T5/T6 + P4-T1/T2.
- **T7 (AK-7):** P1-T1/T2/T3/T4 + P2-T7.
- **UI-Szenario (tester, Moli):** nach P1–P4 (siehe unten).

## Konflikte und Sequenzierung

- **P1** (`overview.py`, `test_lesbar_server.py`) hat keine Überschneidung mit anderen Paketen und darf parallel zu **P2** laufen.
- **P2, P3 und P4** teilen sich `definitions/app/tests/test_mehrfach_status_ui.py` (P2/P3 außerdem `definitions/app/static/js/liste.js`) — sie werden strikt nacheinander vergeben: P1 ∥ P2 → P3 → P4 → P5.
- **A62-Testangleichung ist Pflicht:** `test_p4_t1_checkboxen_nur_fuer_auswahlfaehige_aufgaben` erwartete bisher keine Checkbox auf `wellen/w1.md`; Fixtures/Kommentare und alle `boxen()`-Erwartungen (u. a. P4-T3, P5-T1/T2/T4/T5/T6) sowie Meldungstexte „Aufgabe/Aufgaben“ → „Eintrag/Einträge“ werden in P2/P3 angepasst. Ein paralleler Lauf von P2 und P3 gegen dieselbe Testdatei ist ausgeschlossen.
- **`test_suche.py` und `test_welle_spalte.py`** bleiben unverändert und laufen nur als Regression in P4; keine parallele Bearbeitung dieser Dateien.
- **`meta.py`/`server.py`/`app.js`/`detail.js`/`api.js`/`style.css`** werden nicht geändert; Tests sichern bei `app.js` und `meta.py` das unveränderte Verhalten ab.

## UI-Szenario für `tester` (Moli)

Voraussetzung: eigene Flask-Instanz mit Test-Bundle unter `/tmp/opencode/a63-tester` (nicht `wissen/`), Übersicht geöffnet. Test-Bundle so anlegen, dass der Filter `Offen` **15 Einträge und 0 Tasks** zeigt (gemeldeter Screenshot vom 2026-12-18): mindestens zwei Wellen, zwei Features, ein Plan, ein Concept, ein Playbook, ein Tagesplan und mehrere unbekannte `.md`-Logs/Notizen mit UI-Status `Offen`; zusätzlich ein lesbares Archiv-Log (z. B. `entscheidungen/archiv/log-2026-11.md`, `schreibgeschuetzt: true`, Status `Offen`) und ein unlesbarer Eintrag (ungültige UTF-8-Datei oder defektes Frontmatter, erscheint mit `hinweis: "nicht lesbar"` und Status `Offen`).

1. `#/uebersicht` laden und Statusfilter `Offen` setzen: **15 Zeilen sichtbar, davon 0 Tasks** (kein Eintrag mit `typ: Task`). Jede lesbare, nicht schreibgeschützte Zeile (Wellen, Features, Plan, Concept, Playbook, Tagesplan, unbekannte Logs) trägt eine Checkbox `.auswahl`; das Archiv-Log und der unlesbare Eintrag haben **keine** Checkbox (unlesbarer Eintrag zeigt weiterhin „(nicht lesbar)“). Aktionsleiste ist verborgen; Tagesplan-Block bleibt sichtbar; URL-Hash ist `#/uebersicht`.
2. Eine Welle und ein Feature markieren: Aktionsleiste erscheint mit „2 ausgewählt“ und genau den Knöpfen `Klarung`, `Geschlossen`, `Offen` sowie „Auswahl aufheben“; Klick auf Checkbox/Aktionsknopf öffnet kein Detail, Hash bleibt `#/uebersicht`.
3. `Geschlossen` klicken: zwei sequenzielle `POST /api/meta` mit `{ path, status: "Geschlossen" }` (kein `freigabe`, im Netzwerk/Server-Log prüfbar); Auswahl wird geleert, Aktionsleiste verschwindet, Erfolgsmeldung aus `#meldung` lautet „2 Einträge auf „Geschlossen“ gesetzt.“, keine rote Fehlermeldung; Filter `Offen` bleibt gesetzt, daher verschwinden die beiden geänderten Einträge aus der sichtbaren Liste (13 Zeilen bleiben), kein Seitenwechsel.
4. Seite neu laden (F5): Filter `Offen` bleibt erhalten, die beiden geänderten Einträge bleiben ausgeblendet; Filter auf „Alle“/Statusfilter leeren → beide Zeilen erscheinen nun mit Status `Geschlossen`; nochmal F5 → Status bleibt nach Reload erhalten.
5. Archiv-Log und unlesbarer Eintrag prüfen: Beide bleiben vor und nach dem Wechsel ohne Checkbox; Archiv-Log wird nicht verändert; kein Klick auf deren Zeilen öffnet versehentlich eine Bulk-Aktion.
6. Regression: Detailansicht eines Eintrags zeigt weiterhin genau `Klarung`/`Geschlossen`/`Offen` und ändert einzeln; Wellen-/Aufgaben-Ansicht haben keine Checkboxen/Aktionsleiste; Tagesplan-Block bleibt sichtbar; Suchfeld/Wellenfilter überstehen einen Statuswechsel unverändert.
7. Teil-/Fehlerfall optional gegen das Test-Bundle (kann parallel in einem zweiten Lauf geprüft werden): eine während der Auswahl per Server-403/409 abgelehnte Datei führt nach Statusklick zu roter Meldung mit getrenntem „Geändert“/„Nicht geändert“ nach Titeln (keine Pfade), ohne grüne Erfolgsmeldung; fehlgeschlagener Eintrag bleibt markiert.

## Offene Fragen und Defaults

Keine offenen Fragen. Übernommene Defaults aus der Aufgaben-Datei: (a) ausgeschlossen sind nur `schreibgeschuetzt: true` und unlesbare Einträge; (b) Wellen sind bulk-fähig, ihr `freigabe`-Feld bleibt unverändert und weiterhin nicht über die App setzbar; (c) Erfolgsmeldungen sagen „Einträge“, nicht „Aufgaben“; (d) Datei-Sperren (409) bleiben die Barriere auch ohne `X-Session-Id`, der Menschen-Kanal der UI bleibt unblockiert.

# Verlauf

- 2026-12-18 (Projektleitung, Chat): A63 durch A64 („Übersicht zeigt nur Aufgaben") ersetzt und gestoppt; die Projektleitung hat im Chat entschieden, **A63 abzuschließen (verworfen)**. Status `abgeschlossen`, `phase: 8 Abgeschlossen`, `aktuell: ""`. Die Umsetzung (P1–P4) wurde in A64 zurückgenommen (`19b2930`, `4b2d75d`, `123c5d3`); A62 gilt unverändert (Auswahl nur für Aufgaben, Meldungen „Aufgabe/Aufgaben"). Keine weitere Umsetzung.
