---
type: Task
title: "A62: Mehrere Aufgaben in der Übersicht auf einmal umstatusieren"
description: "In der Übersichtsliste mehrere Aufgaben auswählen und ihren Status gebündelt ändern (z. B. Klarung → Geschlossen oder Offen), ohne die Liste zu verlassen."
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: normal
assigned_to: coder
feature: /features/okf-projekt-manager-spa.md
owner: ai
aktuell: ""
freigabe: true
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

# Planung

## Ansatzentscheidung: sequenzielle `POST /api/meta`-Aufrufe, kein Batch-Endpunkt

Die Umsetzung ruft `POST /api/meta` **je ausgewählter Datei sequenziell** aus `liste.js` auf und sendet nur `{ path, status }` (kein `freigabe`, kein neuer Endpunkt). Ein Batch-Endpunkt in `server.py`/`meta.py` wird bewusst **nicht** gebaut.

Begründung:
- **Atomarität gibt es nur je Datei:** `meta.setzen` schreibt eine Datei atomar; eine gemeinsame Transaktion über mehrere Dateien existiert im Bundle nicht. Ein Batch-Endpunkt könnte Teilfehler nicht atomar verhindern und müsste eine eigene Rollback-/Teilresultat-Semantik erfinden, die AK-6 bereits über die UI abbildet.
- **Bestehende Schutzverträge bleiben Single Source:** Schreibschutz (403 für reservierte Dateien und Archiv, `freigabe`-Verbot), Session-Sperre (409), Whitelist der Statuswerte und Eingabeprüfungen (400) liegen unverändert in `server.py`/`meta.py`/`okf_bundle.py`. Ein Batch-Endpunkt würde diese Prüfungen duplizieren oder verwässern.
- **AK-6 passt zu Einzelresultaten:** Teilfehler werden je Aufgabe gesammelt und klar als „geändert“ / „nicht geändert“ gemeldet; die Liste bleibt stehen, kein falscher Erfolg.
- **Klein und wartbar:** Kein neuer Schreibvertrag, keine neuen API-Regressionstests für einen Batch; die UI orchestriert sequenziell (`await` je Aufgabe, deterministische Reihenfolge, keine parallelen Schreibstöße).
- **Einzige additive Lese-API-Änderung:** Listeneinträge erhalten das Signal `schreibgeschuetzt` (P1), damit die UI schreibgeschützte Einträge (Archiv/Symlink auf reservierte Ziele) schon vor der Auswahl ausblendet — die Regel „die UI folgt dem Server-Signal, keine zweite Namensliste im JS“ (A36) bleibt gewahrt. Der Server-403 bleibt zweite Barriere.

## UI-Aufbau

- **Nur Übersicht:** Checkboxen und Aktionsleiste erscheinen ausschließlich in der Haupttabelle `#tabelle` der Ansicht `uebersicht` (`basis === "uebersicht"`), nicht in Wellen-/Aufgabenliste, nicht in „Zuletzt geändert“ und nicht im Rückfragen-Block.
- **Auswahlfähige Zeilen (AK-1):** Nur Einträge mit `typ === "Task"` und `schreibgeschuetzt !== true`. Wellen, sonstige Typen, unlesbare Einträge (`typ: "unbekannt"`) und schreibgeschützte Einträge (Archiv, Symlink auf reservierte Datei) erhalten **keine** Checkbox.
- **Checkbox in der Titelzelle:** Vor dem Titel, nur bei auswahlfähigen Zeilen: `<input type="checkbox" class="auswahl" data-path="…" aria-label="Aufgabe <Titel> auswählen">`. Die bestehenden Spalten und Kopfzeilen (`Titel`, `Welle`, `Status`, `owner`, `zuletzt geändert`) bleiben unverändert.
- **Auswahlzustand:** `Set` der ausgewählten Pfade in `liste.js` (nur Übersicht). Bei Filter-/Such-/Wellenwechsel wird die Auswahl auf die aktuell sichtbaren, auswahlfähigen Einträge bereinigt (Anzahl zeigt nur Sichtbares). Bei Erfolg wird die Auswahl geleert; bei Teil-/Fehlerfall bleiben nur die fehlgeschlagenen Einträge ausgewählt.
- **Aktionsleiste (AK-2):** Dynamisch (wie Suche/Wellenfilter) oberhalb von `#tabelle` eingehängt (`#uebersicht-auswahl`, `hidden` bei 0 Ausgewählten). Sichtbar mit Text „N ausgewählt“, den drei Statusknöpfen `Klarung`, `Geschlossen`, `Offen` (aus gemeinsamem `STATUS_KNOEPFE`-Modul, keine Duplikatliste) und „Auswahl aufheben“. Bei 0 Ausgewählten sind die Statusaktionen weder sichtbar noch ausführbar (T3).
- **Zeilenklick-Schutz (AK-7):** `oeffneDetail` in `app.js` ignoriert Klicks auf interaktive Elemente (`a`, `button`, `input`, `label`, `select`, `textarea`), damit Checkbox/Knöpfe in Zeilen nicht zur Detailroute `#/detail/…` führen; Klick auf den Titel öffnet weiterhin das Detail.
- **Ablauf Statuswechsel (AK-3/AK-4):** Klick auf Statusknopf → Ausführung sperren (Busy-Flag, Knöpfe/Checkboxen `disabled`) → Meldungen leeren → ausgewählte Einträge sequenziell `postJsonLeise("/api/meta", { path, status })` senden → Ergebnis sammeln → `/api/overview` neu laden (Filter-/Such-/Wellenwerte bleiben in den DOM-Feldern unverändert wirksam; kein Hash-Wechsel) → Auswahl bereinigen → Meldung setzen.
- **Meldungen (AK-4/AK-6):** `postJsonLeise` in `api.js` (wie `getJsonLeise`, ohne globales Fehlerband), damit Fehlschläge je Aufgabe nicht die Zusammenfassung überschreiben. Nur bei vollständigem Erfolg grüne Erfolgsmeldung in `#meldung`, z. B. „1 Aufgabe auf „Klarung“ gesetzt.“ bzw. „N Aufgaben auf „Geschlossen“ gesetzt.“ Keine falsche Erfolgsmeldung; bei Teil- oder Totalausfall rote Meldung in `#fehler`: „Geändert (m): „Titel A“, „Titel B“. Nicht geändert (k): „Titel C“.“ bzw. „Keine Aufgabe geändert. Nicht geändert (k): „Titel C“.“ Titel ohne Pfadangabe (Fallback „ohne Titel“).
- **Kein `innerHTML`, keine neue Abhängigkeit**, alles per `createElement`/`textContent`; Styling in `style.css` (Auswahlzelle, Aktionsleiste, Abstände, deaktivierte Zustände).

## Pakete (TDD: erst Testfälle, dann Umsetzung)

### Paket P1 – Server-Signal `schreibgeschuetzt` in Listeneinträgen
- **Priorität:** hoch
- **Abhängigkeiten/Konflikt:** keine; parallel zu P2/P3 möglich. Überschneidet sich mit keinem anderen Paket.
- **Betroffene Dateien:** `definitions/app/overview.py`, `definitions/app/tests/test_schreibschuetzt_server.py` (ggf. `test_overview.py`)
- **Ziel:** `/api/overview`, `/api/aufgaben`, `/api/wellen` liefern je Eintrag ein boolesches `schreibgeschuetzt` (gleiche Regel wie `details`: `okf_bundle.ist_reserviert(pfad) or ist_reserviert(resolve_path(pfad))`, fail-closed bei Pfadfehler). Bestehende Felder und Sortierung bleiben unverändert; das alte A36-Testkommentar „kein Listenfeld“ wird auf die neue Entscheidung aktualisiert.
- **Testfälle (TDD):**
  - **P1-T1:** Archiv-Aufgabe unter `aufgaben/archiv/a1.md` (`type: Task`) erscheint in `/api/overview` mit `schreibgeschuetzt: true`; normale Aufgabe mit `schreibgeschuetzt: false`; Wellen-Eintrag mit `false`.
  - **P1-T2:** Symlink `aufgaben/getarnt.md` → `log.md` erscheint als Listeneintrag mit `schreibgeschuetzt: true`.
  - **P1-T3:** Unlesbarer Eintrag (`_nicht_lesbarer_eintrag`) trägt ebenfalls `schreibgeschuetzt: false` (normale Datei) bzw. `true` (Archivpfad).
  - **P1-T4:** Bestehende Listenverträge bleiben lesbar: Pflichtfelder (`path`, `typ`, `titel`, `status`, `owner`, `zuletzt_geaendert`) weiter vorhanden; reservierte Namen (`index.md`, `log.md`, `features.md`, `aufgaben/index.md`) fehlen weiterhin in allen drei Listen; `T5` prüft künftig `schreibgeschuetzt` als erwartetes Feld statt „kein Listenfeld“.
- **AK-Bezug:** AK-1 (schreibgeschützte Einträge ohne ausführbare Auswahl), AK-6 (Server-Signal), AK-7 (Listenvertrag, keine Regression).

### Paket P2 – Leiser POST-Helfer in `api.js`
- **Priorität:** mittel
- **Abhängigkeiten/Konflikt:** keine; parallel zu P1/P3/P4 möglich, Voraussetzung für P5. Betroffen nur `api.js` und `test_static.py`.
- **Betroffene Dateien:** `definitions/app/static/js/api.js`, `definitions/app/tests/test_static.py`
- **Ziel:** `postJsonLeise(pfad, daten)` analog zu `getJsonLeise` auf `anfrage(..., still = true)`; `postJson` bleibt unverändert und nutzt denselben POST-Aufbau.
- **Testfälle (TDD):**
  - **P2-T1:** `postJsonLeise` ist exportiert; `postJson` bleibt exportiert und sendet weiter `POST`, JSON-Header/`body`.
  - **P2-T2:** Bei HTTP 403/409 oder Netzwerkfehler liefert `postJsonLeise` `null` und schreibt **nicht** in `#fehler`; bei 200 liefert es die JSON-Antwort (Node-Harness mit Fetch-Stab).
  - **P2-T3:** Bestehende `api.js`-Tests (Timeout, leerer Body, kein `loescheFehler` im Erfolgsfall) bleiben grün.
- **AK-Bezug:** AK-6 (Fehler je Aufgabe ohne Überschreiben der Sammelmeldung), AK-7 (bestehender `postJson`-Weg unverändert).

### Paket P3 – Gemeinsame Statusknopf-Konstanten extrahieren
- **Priorität:** mittel
- **Abhängigkeiten/Konflikt:** keine; parallel zu P1/P2; Voraussetzung für P4. Betroffen `detail.js` und neues Modul, keine Überschneidung mit P4/P5-Dateien.
- **Betroffene Dateien:** neues `definitions/app/static/js/status_aktionen.js`, `definitions/app/static/js/detail.js`, `definitions/app/tests/test_detail.py`
- **Ziel:** `STATUS_KNOEPFE = ["Klarung", "Geschlossen", "Offen"]` als einzige Quelle in `status_aktionen.js`; `detail.js` importiert und re-exportiert sie (`detail.STATUS_KNOEPFE` bleibt für Tests/API identisch); `liste.js` nutzt später dieselbe Quelle.
- **Testfälle (TDD):**
  - **P3-T1:** `detail.STATUS_KNOEPFE` liefert weiterhin exakt `["Klarung", "Geschlossen", "Offen"]`; verbotene Pipeline-Status fehlen.
  - **P3-T2:** `status_aktionen.js` exportiert dieselbe Liste; `detail.js` enthält keine zweite Literalliste; bestehende Detail-Tests bleiben unverändert grün.
- **AK-Bezug:** AK-2/AK-3 (nur erlaubte Statusaktionen), AK-7 (Detailverhalten unverändert).

### Paket P4 – Mehrfachauswahl und Aktionsleiste in der Übersicht
- **Priorität:** hoch
- **Abhängigkeiten/Konflikt:** benötigt P3; kann parallel zu P1/P2 laufen. **Konflikt mit P5** (beide `liste.js`, beide `test_mehrfach_status_ui.py` → nicht parallel vergeben).
- **Betroffene Dateien:** `definitions/app/static/js/liste.js`, `definitions/app/static/js/app.js`, `definitions/app/static/style.css`, neues `definitions/app/tests/test_mehrfach_status_ui.py`
- **Ziel:** Auswahl-UI vollständig ohne Schreibaktion: Checkboxen nur für auswahlfähige Aufgaben der Hauptübersicht, Auswahl-Set mit Bereinigung bei Filterwechsel, Aktionsleiste mit Zähler/Statusknöpfen/Aufheben, Zeilenklick-Schutz, CSS.
- **Testfälle (TDD, Node-Mini-DOM aus `dom_helfer.py` mit eigenem Seiten-/Fetch-Gerüst in der Testdatei):**
  - **P4-T1 (AK-1):** Übersicht mit zwei Aufgaben (`typ: Task`, `schreibgeschuetzt: false`), einer Welle und einer schreibgeschützten Aufgabe (`schreibgeschuetzt: true`) sowie einem unlesbaren Eintrag: nur die beiden auswahlfähigen Aufgaben tragen `input[type=checkbox].auswahl`; Wellen/schreibgeschützte/unlesbare keine Checkbox.
  - **P4-T2 (AK-1/AK-2/T3):** Ohne Auswahl ist `#uebersicht-auswahl` verborgen und keine Statusaktion ausführbar/sichtbar; nach Markieren von zwei Checkboxen zeigt die Leiste „2 ausgewählt“ und genau drei Statusknöpfe `Klarung`, `Geschlossen`, `Offen`; „Auswahl aufheben“ leert Auswahl, setzt Checkboxen auf `false` und verbirgt die Leiste wieder.
  - **P4-T3 (AK-1/AK-5):** Filter-/Suchwechsel, der eine ausgewählte Aufgabe ausblendet, entfernt sie aus der Auswahl und aktualisiert die Anzahl; sichtbare ausgewählte Einträge bleiben markiert.
  - **P4-T4 (AK-1/AK-7):** Aufgaben- und Wellen-Ansicht sowie „Zuletzt geändert“/Rückfragen-Block enthalten keine Checkboxen und keine Aktionsleiste; Spaltenköpfe der Übersicht bleiben `["Titel", "Welle", "Status", "owner", "zuletzt geändert"]`.
  - **P4-T5 (AK-7):** Klick auf Checkbox oder Aktionsknopf in einer Zeile löst keine Hash-Navigation `#/detail/…` aus; Klick auf den Titel/Zeileninhalt setzt weiterhin `#/detail/<pfad>` (app.js-Prädikat für interaktive Ziele + Node-Test).
  - **P4-T6 (AK-7):** `liste.js`/`app.js` verwenden kein `innerHTML`, keine neue Abhängigkeit; CSS-Klassen für Leiste/Checkbox sind in `style.css` vorhanden.
- **AK-Bezug:** AK-1, AK-2, AK-3 (UI-Grundlage ohne Schreiben), AK-5 (Auswahlbereinigung), AK-7.

### Paket P5 – Statuswechsel für alle ausgewählten Aufgaben, Meldungen und Teilfehler
- **Priorität:** hoch
- **Abhängigkeiten/Konflikt:** benötigt P4 und P2; **Konflikt mit P4** (gleiche Dateien, zwingend danach). Keine Überschneidung mit P1/P3/P6.
- **Betroffene Dateien:** `definitions/app/static/js/liste.js`, `definitions/app/tests/test_mehrfach_status_ui.py` (Erweiterung; ggf. `test_suche.py`/`test_welle_spalte.py` nur als Regression)
- **Ziel:** Statusknopf der Aktionsleiste schreibt alle ausgewählten Aufgaben sequenziell über `POST /api/meta` (Menschen-Kanal, nur `path`+`status`), sammelt Erfolge/Fehler, lädt die Übersicht unter Erhalt von Filtern/Suche/Welle neu und meldet eindeutig; Busy-Schutz gegen Doppelklick.
- **Testfälle (TDD):**
  - **P5-T1 (AK-3/AK-4/T1):** Zwei Aufgaben im Status `Klarung` markieren, `Geschlossen` klicken: Fetch-Stab sieht zwei sequenzielle `POST /api/meta` mit `{path, status: "Geschlossen"}` (kein `freigabe`); nach erfolgreichem Neuladen zeigen beide Zeilen `Geschlossen`, Auswahl ist geleert, Leiste verborgen, `#meldung` enthält „2 Aufgaben auf „Geschlossen“ gesetzt.“, Hash bleibt bei `#/uebersicht`.
  - **P5-T2 (AK-3/AK-4/T2):** Eine Aufgabe auswählen → `Offen`: genau ein POST, Zeile zeigt `Offen`, weiterhin Übersicht, Erfolgsmeldung „1 Aufgabe auf „Offen“ gesetzt.“ (Singular).
  - **P5-T3 (AK-5/T4):** Mit aktivem Suchbegriff sowie Status-/Wellenfilter: Auswahl und Statuswechsel ändern die Filterwerte nicht; nach Neuladen bleibt die Filterung wirksam (z. B. eine auf `Geschlossen` gesetzte Aufgabe verschwindet aus dem Filter `Klarung`, andere Treffer bleiben), Suchfeldwert unverändert, kein Seitenwechsel.
  - **P5-T4 (AK-6/T5):** Alle ausgewählten Aufgaben erhalten 403 (z. B. serverseitiges Schutzsignal/Symlink): kein Erfolg in `#meldung`, `#fehler` nennt die nicht geänderten Aufgaben („Keine Aufgabe geändert. Nicht geändert (n): …“), Liste bleibt stehen, keine Zeile fälschlich auf neuem Status, Auswahl der fehlgeschlagenen bleibt erhalten.
  - **P5-T5 (AK-6/T6):** Zwei ausgewählte Aufgaben, erste Antwort 200, zweite 409 (Sperre): beide POSTs werden versucht; Neuladen zeigt die erste Änderung; `#fehler` trennt „Geändert (1): „Titel 1““ und „Nicht geändert (1): „Titel 2““; nur die fehlgeschlagene Aufgabe bleibt ausgewählt; Filter bleiben unverändert.
  - **P5-T6 (AK-6):** Doppelklick/Parallelklick auf Statusknopf während laufender Requests erzeugt je ausgewählter Aufgabe nur einen POST; Knöpfe/Checkboxen sind währenddessen `disabled` und danach wieder bedienbar.
  - **P5-T7 (AK-6):** Fehlgeschlagener `postJsonLeise`-Aufruf schreibt nicht selbst ins globale `#fehler`; dort steht ausschließlich die zusammengesetzte Zusammenfassung. Ein Neulade-Fehler nach erfolgreichem Schreiben darf nicht als Erfolg gemeldet werden.
  - **P5-T8 (AK-7):** Detail-Statuswechsel (`detail.js`) unverändert; nach Reload öffnet Zeilenklick weiterhin das Detail; Wellen-/Aufgaben-Ansicht bleiben ohne Bulk-Bedienung; Tagesplan-Block und bestehende Filter-/Such-Tests bleiben grün.
- **AK-Bezug:** AK-3, AK-4, AK-5, AK-6, AK-7 sowie T1–T6 der Aufgabe.

### Paket P6 – Dokumentation und OKF-Pflege
- **Priorität:** niedrig
- **Abhängigkeiten/Konflikt:** nach grünem P5; keine Code-Überschneidung mit P1–P5. Keine parallele Abhängigkeit.
- **Betroffene Dateien:** `README.md`, `wissen/features/okf-projekt-manager-spa.md`, `wissen/log.md`, `wissen/entscheidungen/log.md`
- **Ziel:** Funktion „Mehrfachauswahl + Statuswechsel in der Übersicht“ in README (Listen-/Schreibschutz-Abschnitt) beschreiben; Feature-Eintrag in `features/okf-projekt-manager-spa.md`; Logeintrag in `wissen/log.md`; Entscheidung „sequenzielle `POST /api/meta`-Aufrufe statt Batch-Endpunkt“ kurz im Entscheidungslog festhalten.
- **Testfälle (TDD/Doku-Prüfung):** Textbeleg in README/Feature/Log vorhanden; keine veraltete Aussage „Listen haben keine Schreibaktionen / kein Listenfeld `schreibgeschuetzt`“; Links/Überschriften konsistent; keine Code-/Teständerung.
- **AK-Bezug:** AK-7 (Doku spiegelt Verhalten), Nachvollziehbarkeit der Ansatzentscheidung.

## Zuordnung der Aufgabe-Testfälle T1–T6

- **T1 (Mehrfach):** P4 (Auswahl/Zähler) + P5-T1.
- **T2 (Einzel/Rückweg):** P5-T2.
- **T3 (Auswahl leer):** P4-T2.
- **T4 (Filter/Suche):** P4-T3 + P5-T3.
- **T5 (Schutz):** P1-T1/T2 + P4-T1 + P5-T4.
- **T6 (Teilfehler):** P5-T5.
- **UI-Szenario (tester, Moli):** nach P4/P5 (siehe unten).

## UI-Szenario für `tester` (Moli)

Voraussetzung: laufende App mit Test-Bundle (nicht `wissen/`), Übersicht geöffnet; Testdaten mit mehreren Aufgaben (u. a. Status `Klarung`/`Offen`), mindestens einer Welle, einer Archiv-/schreibgeschützten Aufgabe und optional einer gesperrten Aufgabe.
1. Übersicht laden: Aufgabenzeilen haben Checkboxen; Wellen-Zeile und schreibgeschützte/Archiv-Aufgabe haben **keine** Checkbox; Aktionsleiste ist nicht sichtbar.
2. Zwei `Klarung`-Aufgaben markieren: Aktionsleiste erscheint mit „2 ausgewählt“ und den Knöpfen `Klarung`, `Geschlossen`, `Offen`, „Auswahl aufheben“; URL-Hash bleibt `#/uebersicht`, kein Detail öffnet sich.
3. `Geschlossen` klicken: beide Zeilen zeigen `Geschlossen`, Liste bleibt sichtbar, Auswahl ist geleert, Aktionsleiste verschwindet, Erfolgsmeldung nennt 2 geänderte Aufgaben.
4. Eine Aufgabe auswählen und `Offen` klicken: Zeile zeigt `Offen`, Erfolgsmeldung nennt 1 Aufgabe; Seite neu laden (F5): Status bleibt erhalten.
5. Suchbegriff und ggf. Status-/Wellenfilter setzen, eine sichtbare Aufgabe auswählen und Status ändern: Filter-/Suchfeldwerte bleiben unverändert, Ansicht bleibt konsistent (geänderte Aufgabe verschwindet ggf. aus dem Statusfilter), kein Seitenwechsel.
6. Schutz-/Fehlerfall (Test-Bundle): schreibgeschützte Aufgabe hat keine Checkbox; eine während der Auswahl gesperrte Aufgabe führt nach Statusklick zu roter Fehlermeldung, die „geändert“ und „nicht geändert“ klar trennt, ohne grüne Erfolgsmeldung; Liste bleibt stehen; fehlgeschlagene Aufgabe bleibt ausgewählt.
7. Regression: Detailansicht zeigt weiterhin genau `Klarung`/`Geschlossen`/`Offen` und ändert einzeln; Wellen-/Aufgaben-Ansicht haben keine Checkboxen; Tagesplan-Block bleibt sichtbar.

## Offene Fragen

Keine. Festgelegte Defaults: (a) nur `typ === "Task"` ohne `schreibgeschuetzt: true` ist auswahlfähig; (b) Fehlermeldungen nennen Aufgabentitel, nie Dateipfade; (c) Teilfehler lassen nur die fehlgeschlagenen Aufgaben ausgewählt; (d) bei fehlendem `schreibgeschuetzt`-Feld gilt die Aufgabe als auswahlfähig und der Server-403 bleibt die Barriere (wie in der Detailansicht).

# Ergebnisse
- 2026-12-17 (PM): Aufgabe von der Projektleitung im Chat beauftragt („Status von mehreren Aufgaben auf einmal ohne die Liste zu verlassen ändern, z. B. von Klärung auf geschlossen und so weiter"). Als **A62** angenommen: Kennung im Titel, Datei `a62-mehrfach-status-aenderung.md`, Index-Eintrag, `task_status: offen`, `phase: 2 Planung`, `freigabe: false` (fail-closed). Nächster Schritt: `planner`-Feinplanung nach TDD; Umsetzung erst nach `freigabe: true`.
- 2026-12-17 (Projektleitung, Chat): **freigegeben** („ist freigegeben umsetzen"). Gate ist offen (`freigabe: true`). Nächster Schritt: `planner`-Feinplanung nach TDD; danach Umsetzung über `coder` → `reviewer` → `tester` → `documenter`.
- 2026-12-17 (planner): Feinplanung abgeschlossen — Abschnitt `# Planung` mit P1–P6 (TDD-Testfälle, AK-Zuordnung, Dateien/Konflikte), Ansatzentscheidung **sequenzielle `POST /api/meta`-Aufrufe statt Batch-Endpunkt**, UI-Aufbau und Moli-Szenario. `task_status: geplant`, `phase: 3 Freigabe`, `aktuell: ""`; keine Code- oder Doku-Änderung außerhalb dieser Aufgabe. Nächster Schritt: Beauftragung P1/P3 (parallel) → P4 → P5 (P2 parallel zu P4) → P6.
- 2026-12-17 (PM, Master-Kontrolle): Planung angenommen — Ansatz (sequenziell über `POST /api/meta`, additiv `schreibgeschuetzt` in Listen), Pakete P1–P6, Testfälle T1–T6 und Moli-Szenario sind prüfbar und konfliktfrei. P1 und P2+P3 parallel beauftragt; P4/P5 danach, P6 nach grünem P5.
- 2026-12-17 (coder): P1 umgesetzt — `overview.py` liefert `schreibgeschuetzt` in `/api/overview`, `/api/aufgaben`, `/api/wellen` (gemeinsame Regel inkl. Symlink/fail-closed); A36-Tests angepasst. Fokussiert **27 passed**, Nachbartests **195 passed**.
- 2026-12-17 (coder): P2+P3 umgesetzt — `postJsonLeise` in `api.js`, gemeinsame `STATUS_KNOEPFE` in neuem `status_aktionen.js`, `detail.js` re-exportiert sie. Fokussiert `test_static.py`+`test_detail.py` **146 passed**, Nachbartests **571 passed**.
- 2026-12-17 (reviewer): Review P1–P3 **ohne kritische Befunde** (173 fokussierte Tests grün). Kleine Hinweise: optionale Performance-/Testkopplungsverbesserung in `overview.py`/`test_schreibschuetzt_server.py`; A36-Kommentar in `detail.js` bei P5/P6 aktualisieren.
- 2026-12-17 (coder): P4 umgesetzt — Checkbox-Mehrfachauswahl nur für auswahlfähige Aufgaben, dynamische Aktionsleiste `#uebersicht-auswahl`, Auswahlbereinigung bei Filter/Suche/Welle, Zeilenklick-Schutz, CSS; **14** neue UI-Tests, direkt betroffene Nachbartests **582 + 268 + 9 passed**. P5 (Statuswechsel) beauftragt.
- 2026-12-17 (reviewer): Review P4 **ohne kritische/blockierende Befunde** (41 fokussierte Tests grün); kleine Robustheitshinweise optional (`istAuswahlfaehig` mit Pfadprüfung, Selektor auf `#tabelle` eingrenzen, T3-Absicherung).
- 2026-12-17 (coder): P5 umgesetzt — sequenzieller Statuswechsel über `postJsonLeise("/api/meta", { path, status })`, Busy-Schutz, Erfolgs-/Teilfehlermeldungen mit Titeln, Neuladen unter Erhalt von Filtern/Suche/Welle, fehlgeschlagene Auswahl bleibt; `detail.js`-Kommentar aktualisiert. `test_mehrfach_status_ui.py` **23 passed**, direkt betroffene Nachbartests **592 + 241 passed**.
- 2026-12-17 (documenter): P6 (Dokumentation/OKF-Pflege) erledigt — [README.md](/README.md) um „Mehrfachauswahl + Statuswechsel in der Übersicht“ sowie das Listenfeld `schreibgeschuetzt` ergänzt (Funktionen der Oberfläche, Schreibschutz-Signal, Datenhaltung); [Feature OKF Projekt-Manager](/features/okf-projekt-manager-spa.md) um Verweis auf A62 und Stand ergänzt; [Projekt-Log](/log.md) unter 2026-12-17 und [Entscheidungslog](/entscheidungen/log.md) mit „Sequenzielle POST /api/meta-Aufrufe statt Batch-Endpunkt“ gepflegt. Keine Code-/Teständerungen, keine veralteten Aussagen „Listen haben keine Schreibaktionen“/„kein Listenfeld schreibgeschuetzt“ gefunden.
- 2026-12-17 (reviewer): Review P5 **ohne kritische Befunde** (122 fokussierte Tests grün). Kleine, nicht blockierende Hinweise: Kombination von Teilfehler- und Neulade-Fehler-Meldung im Randfall, Truthiness-Annahme bei 204-Antworten, Titel-Fallback „—“ statt „ohne Titel“, Filter während Busy optional sperren, expliziter Pfad-Ausschluss im Test.
- 2026-12-17 (tester): Moli-Szenario gegen eigene Flask-Instanz mit Test-Bundle unter `/tmp/opencode/a62-tester` **vollständig bestanden** (Screenshots/JSON dort): Checkboxen nur für auswahlfähige Aufgaben, Aktionsleiste/Zähler, zwei Klarung-Aufgaben → Geschlossen (2 sequentielle POST /api/meta), Einzel-Rückweg Offen inkl. Reload, Erhalt von Filter/Suche/Welle, Schutz-/Teilfehlerfall (200/403 mit getrennten Meldungen und Auswahl der fehlgeschlagenen Aufgabe), Regression Detail/Wellen/Aufgaben/Tagesplan. Fokussierte Tests **334 passed**, zuvor fokussiert **209 passed**. Hinweis: Eine reine A50-Session-Sperre blockiert den Menschen-Kanal der UI nicht (kein X-Session-Id-Header, 409 nur mit Session-Header); kein A62-Produktfehler.
- 2026-12-17 (PM): Aufgaben-Gate erfüllt — P1–P6 umgesetzt, Review P1–P5 ohne kritische Befunde, Moli-Szenario grün, TDD-/Nachbartests grün, Doku/OKF gepflegt, Commits `14dc4ba`, `a18dc9c`, `8bdc2ff` plus Doku-Commit gepusht. `task_status: zur Abnahme`, `phase: 7 Dokumentation`, `aktuell: ""`; Abnahme durch die Projektleitung ausstehend.
- 2026-12-18 (Projektleitung, Chat): **abgenommen** („A62 Abgenommen"). Status `abgeschlossen`, `phase: 8 Abgeschlossen`, Live-Status geleert. Die Umsetzung bleibt unverändert; A63 (Auswahl auf alle Einträge) wurde durch A64 ersetzt und gestoppt — die A62-Auswahlregel (`typ: Task`) bleibt damit bestehen.
