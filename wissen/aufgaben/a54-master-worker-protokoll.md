---
type: Task
title: "A54: Master-Worker-Protokoll"
description: Master-Session steuert Worker-Sessions verbindlich über einen Push-fähigen Kanal mit Statuspflicht, automatischer Kanalprüfung und einer Wache, die hängende Worker erkennt und bis zur Unterbrechung eskaliert.
task_status: offen
phase: 2 Planung
priority: hoch
assigned_to: planner
feature: /features/session-kommunikation.md
welle: wellen/w3.md
owner: ai
aktuell: ""
---

# Ziel

Die Master-Session soll die Kontrolle über beliebig viele Worker-Sessions halten. Jeder Worker kann selbst beliebig viele Subagenten betreiben; der Master sieht deren Stand über den `unter_agenten`-Baum. Damit Koordination zuverlässig funktioniert, darf der Kanal nicht nur ein Datei-Postfach sein, das ein Worker mitten im Lauf nie liest: Nachrichten müssen zugestellt werden, Worker müssen regelmäßig prüfen und antworten, und der Master braucht eine Wache, die ausbleibende Antworten erkennt und eskaliert.

Das Datei-Postfach bleibt der dauerhafte, auditierbare Kanal (senden/lesen/quittieren); Push und Automationen ergänzen ihn.

# Entscheidungen der Projektleitung (2026-12-13)

- **Push erlaubt:** Der Master darf Worker nativ anstoßen (`opencode run --session <ID> -p "<Nachricht>"`); dadurch entstehende Modellkosten sind erlaubt.
- **Unterbrechen erlaubt:** Der Master darf hängende Worker-Sessions unterbrechen.
- **Statusfrist:** 10 Minuten ohne Antwort gelten als Auffälligkeit; die Frist wird als Parameter umgesetzt und nach Bedarf angepasst, wenn sie sich in der Praxis nicht bewährt.
- **Kanalprüfung:** Automatisches Intervall von 10 Minuten.
- **Subagenten:** Sie bleiben im `unter_agenten`-Baum des Workers (keine eigenen Registry-Einträge).
- **Eigene Aufgabe:** A54 statt Integration in A50.

# Akzeptanzkriterien

- **AK-1 (Nachrichtenprotokoll):** Nachrichten tragen `id`, `art` (`auftrag`/`statusabfrage`/`antwort`/`status`), `bezug` (ID der Anfrage), optional `faellig` und `prioritaet`. Alte Nachrichten ohne diese Felder bleiben lesbar und quittierbar (abwärtskompatibel).
- **AK-2 (Statusmodell):** Die Registry kennt je Session `aufgabe`, `taetigkeit`, `letzte_antwort` und einen Arbeitsstatus (`arbeitet`/`wartet`/`blockiert`/`fertig`). `session.py status` zeigt Aufgabe, Tätigkeit, Arbeitsstatus, Subagenten-Anzahl, ungelesene Nachrichten und die letzte Antwort.
- **AK-3 (Push):** Ein Befehl stößt eine Worker-Session nativ an (`opencode run --session … -p …`), läuft im Hintergrund und protokolliert Erfolg/Fehler. Das Verhalten bei beschäftigter Session (Einreihung statt Abbruch des laufenden Turns) ist vor der Umsetzung zu verifizieren und in der Doku zu beschreiben.
- **AK-4 (Kanalpflicht per Automation):** Pro Worker wird eine Automation (10 Minuten) angelegt, die das Postfach prüft und den Status an den Master meldet; der Master hat eine eigene Wache-Automation. Automationen sind idempotent (keine Duplikate) und werden beim Beenden eines Workers entfernt oder pausiert.
- **AK-5 (Wache):** `session.py wache` meldet: Heartbeat älter als Frist, ungelesene Nachricht älter als Frist, Sperre älter als TTL, Statusabfrage ohne Antwort. Ausgabe mit Session, Grund und Alter; `--frist` überschreibt die 10 Minuten; Exit-Code signalisiert Auffälligkeiten.
- **AK-6 (Eskalation):** Stufe 1 erneut anstoßen, Stufe 2 unterbrechen, Stufe 3 Telegram an die Projektleitung. Jede Stufe wird im Session-Log protokolliert; ohne Telegram-Konfiguration bleibt Stufe 3 ein Hinweis in der Ausgabe.
- **AK-7 (Regeln):** `AGENTS.md` und `definitions/AGENTS.md` enthalten byte-identisch den Abschnitt „Master-Worker-Koordination": Worker lesen das Postfach bei Rundenstart/-ende, nach jedem Subagenten und vor `claim`/`release`; Statusabfragen werden nie ignoriert; Subagenten werden mit `session.py unter` eingetragen; Blockaden werden sofort gemeldet. Der Abschnitt wird mit A50 („Session-Koordination") zusammengeführt, nicht doppelt angelegt.
- **AK-8 (App):** Der Sessions-Reiter zeigt (sofern mit A49 vereinbar) Arbeitsstatus, Aufgabe, Tätigkeit, Subagenten und ungelesene Nachrichten; ein Worker in Auffälligkeit ist sichtbar markiert.
- **AK-9 (Tests):** Unit-Tests für Protokoll-Kompatibilität, Statusfelder, Wache-Schwellen und Eskalationsstufen; ein Integrationstest mit Fake-Sessions für den vollen Ablauf (Nachricht → Push-Fallback → Wache → Unterbrechung); Regel-Dateien byte-identisch.
- **AK-10 (Abschluss):** Root-Suite grün, Spiegel erzeugt, Stand committed und gepusht.

# Testfälle (TDD, Vorschlag für den planner)

Testdateien: `definitions/tools/tests/test_session.py` (erweitern), `definitions/tools/tests/test_postfach.py` (erweitern), neu `definitions/tools/tests/test_master_worker.py`; `definitions/app/tests/test_sessions_api.py`/`test_sessions_ui.py` bei App-Umfang.

- **T1:** Alte Nachricht ohne `art`/`bezug` → lesbar, quittierbar, keine Migration nötig.
- **T2:** Statusabfrage mit `faellig` → Worker-Antwort referenziert `bezug`.
- **T3:** `status` zeigt Aufgabe, Tätigkeit, Arbeitsstatus, Subagenten, ungelesene Nachrichten.
- **T4:** Wache: Heartbeat zu alt → Auffälligkeit mit Grund.
- **T5:** Wache: ungelesene Statusabfrage älter als Frist → Auffälligkeit.
- **T6:** Wache: Sperre über TTL → Auffälligkeit.
- **T7:** Eskalation: keine Reaktion → Stufe 1 (Push), weiter keine Reaktion → Stufe 2 (Unterbrechung), Stufe 3 (Telegram-Hinweis) ohne Konfiguration nur Ausgabe.
- **T8:** Automation idempotent anlegen; Ende des Workers pausiert/entfernt sie.
- **T9:** Regel-Dateien enthalten den Abschnitt und sind sha256-gleich.
- **T10:** Regression: bestehende Postfach-/Claim-/Abgleich-Tests bleiben grün.

# Betroffene Dateien (Vorschlag)

- `definitions/tools/session.py` (Protokoll, Status, Wache, Push/Eskalation)
- `definitions/tools/tests/test_session.py`, `test_postfach.py`, neu `test_master_worker.py`
- `definitions/app/sessions_api.py` und Sessions-Reiter (`definitions/app/static/...`) bei App-Umfang
- `AGENTS.md` und `definitions/AGENTS.md` (byte-identisch)
- `README.md`/`definitions/README.md` (Kanal, Push, Fristen, Eskalation)
- `wissen/features/session-kommunikation.md` (Zugehörige Aufgaben)

# Abhängigkeiten & Kontext

- **A50:** bringt den Abschnitt „Session-Koordination" und die Sperr-Durchsetzung; A54 erweitert ihn um Master-Worker-Pflichten.
- **A48:** Postfach-Basis (Nachrichten, Quittung).
- **A49:** Sessions-Reiter für die App-Anzeige.
- **A51:** Datei-Locks sind orthogonal; nicht voraussetzen.

# Offene Fragen (beim Planen klären)

- Welchen CLI-/API-Weg nutzt die Unterbrechung außerhalb der Code-Mode-Tools (`opencode api`-Operation ermitteln)?
- Soll der Push-Befehl im Vordergrund auf eine Antwort warten oder immer im Hintergrund laufen?
- Wird die Automation pro Worker vom Master oder vom Worker selbst angelegt?
