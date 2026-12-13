---
type: Task
title: "A54: Master-Worker-Protokoll"
description: Master-Session steuert Worker-Sessions verbindlich über einen Push-fähigen Kanal mit Statuspflicht, automatischer Kanalprüfung und einer Wache, die hängende Worker erkennt und bis zur Unterbrechung eskaliert.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: hoch
assigned_to: planner
feature: /features/session-kommunikation.md
welle: wellen/w3.md
owner: ai
aktuell: ""
freigabe: true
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
- **AK-3 (Push):** Ein Befehl stößt eine Worker-Session nativ an (`opencode run --session … "<Text>"`), läuft im Hintergrund und protokolliert Erfolg/Fehler. Das Verhalten bei beschäftigter Session (Einreihung statt Abbruch des laufenden Turns) ist vor der Umsetzung zu verifizieren und in der Doku zu beschreiben.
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

# Feinplan (TDD)

**Quelle der Wahrheit:** `definitions/` (Spiegel `tools/` entsteht über `bash definitions/setup.sh . --force`; nie den Spiegel editieren). Jedes Paket läuft Red → Green → Refactor. Test-Bundles immer über `tmp_path` + `BUNDLE_ROOT` (Muster `test_postfach.py`), Prozesse/Zeit über `monkeypatch` faken – keine echten Sessions, Prozesse oder Uhrzeiten in Tests.

**Geklärte offene Fragen (2026-12-13, gegen den laufenden OpenCode-Server geprüft):**

- **Unterbrechung:** `opencode api session.interrupt --param sessionID=<ID>` (OpenAPI-Operation `session.interrupt`, `POST /api/session/{sessionID}/interrupt`).
- **Push/Zustellung:** `opencode run --session <ID> "<Text>"` (Entscheidung der Projektleitung; die Nachricht ist positional, `-p` kennt der CLI-Befehl nicht). Für geordnete Zustellung bietet die API `session.prompt` mit `delivery: "queue"` (wartet, bis der laufende Turn fertig ist) bzw. `"steer"` (Standard, liefert mitten im Lauf); bei beschäftigter Session wird also eingereiht statt abgebrochen. Das konkrete Verhalten von `opencode run` wird in P3 per Spike verifiziert und dokumentiert.
- **Automationen:** `opencode api experimental.automation.create` mit `{sessionID, name, trigger: {type: "every", every: "10 minutes"}, action: {type: "prompt", prompt: …}}`; Auflisten `experimental.automation.list`, Pausieren `…/{id}/pause`, Entfernen `DELETE …/{id}`. Der Worker legt seine Kanalprüfung selbst an (idempotent über den Namen); `ende` pausiert/entfernt sie. Die Master-Wache legt der Master explizit an.
- **Push im Hintergrund:** Standard ist Hintergrund (`--warten` für den Vordergrund), weil der Master nie auf einen Worker-Turn blockieren soll.

**Test-ID-Zuordnung:** T1 → P1, T2 → P1, T3 → P2, T4–T6 → P4, T7 → P5, T8 → P6, T9 → P7, T10 → alle Pakete (Regression).

---

## P1 – Nachrichtenprotokoll (AK-1, T1, T2)

**Ziel:** Nachrichten tragen `id`, `art` (`auftrag`/`statusabfrage`/`antwort`/`status`), `bezug`, optional `faellig` und `prioritaet`; alte Nachrichten ohne diese Felder bleiben lesbar und quittierbar.

**Dateien:** `definitions/tools/session.py` (`NACHRICHT_FELDER`, `sende_nachricht`, `cmd_nachricht_senden`, `cmd_postfach_lesen`, Parser), `definitions/tools/tests/test_postfach.py`.

**Testfälle (zuerst schreiben):**
- T1a: Alte JSON-Nachricht ohne `art`/`bezug`/`id` → `postfach lesen` zeigt sie, `postfach quittieren` verschiebt sie nach `gelesen/` (keine Migration).
- T1b: `nachricht senden` schreibt `id` (eindeutig, = Dateistamm), `art` (Default `auftrag`), `bezug` (Default `""`), `faellig`/`prioritaet` (Default `""`); zwei Nachrichten derselben Mikrosekunde haben verschiedene `id`s.
- T1c: Ungültige `art` oder unparsbares `faellig` → Exit 2, keine Datei.
- T2: Statusabfrage mit `--art statusabfrage --faellig <ISO>`; die Antwort mit `--art antwort --bezug <id-der-abfrage>` verweist auf die Abfrage; `postfach lesen` zeigt `art`/`bezug`/`faellig` an.

**Abhängigkeiten:** keine.

---

## P2 – Statusmodell (AK-2, T3)

**Ziel:** Die Registry kennt je Session `aufgabe`, `taetigkeit`, `letzte_antwort` und `arbeitsstatus` (`arbeitet`/`wartet`/`blockiert`/`fertig`); `session.py status` zeigt Aufgabe, Tätigkeit, Arbeitsstatus, Subagenten-Anzahl, ungelesene Nachrichten und letzte Antwort.

**Dateien:** `definitions/tools/session.py` (`REGISTRY_FELDER`, `_standard_eintrag`, `cmd_claim`, `cmd_release`, `cmd_status`, neuer Befehl `arbeitsstatus`), `definitions/tools/tests/test_session.py`.

**Testfälle:**
- T3a: `claim` setzt `aufgabe` = Aufgabenkennung und `arbeitsstatus: arbeitet`; `release` setzt `arbeitsstatus: fertig` und leert `aufgabe` (Ergebnis bleibt im Log).
- T3b: `arbeitsstatus --status wartet|blockiert|arbeitet|fertig --taetigkeit "…"` aktualisiert die Felder; ungültiger Status → Exit 2.
- T3c: Eine gesendete `antwort` (P1) aktualisiert `letzte_antwort` der Absender-Session auf die Sendezeit.
- T3d: `status` zeigt für jede Session Aufgabe, Tätigkeit, Arbeitsstatus, Anzahl Subagenten, Anzahl ungelesener Nachrichten, letzte Antwort; alte Registry ohne die Felder → Defaults (`""`/`arbeitet`), kein Fehler.
- T3e: `start` ergänzt fehlende neue Felder idempotent, überschreibt bestehende nicht.

**Abhängigkeiten:** P1 (`art: antwort`).

---

## P3 – Push-Kanal (AK-3)

**Ziel:** Ein Befehl stößt eine Worker-Session nativ an (`opencode run --session … "<Text>"`), läuft standardmäßig im Hintergrund und protokolliert Erfolg/Fehler; `--warten` wartet auf das Ende.

**Dateien:** `definitions/tools/session.py` (Helfer `_opencode_befehl`, `push_anstossen`, `cmd_push`, Parser), neu `definitions/tools/tests/test_master_worker.py`.

**Testfälle:**
- T-Push-1: Ein Fake-`opencode`-Skript im `PATH` (schreibt seine Argumente in eine Datei) erhält exakt `run --session <ID> <Text>` (positional, ohne `-p` — korrigiert 2026-12-13 nach Ist-Abgleich: Code `session_master_worker.py:308` und Test `test_master_worker.py:154-168` nutzen positional); Rückgabewert 0 → Logzeile „Push … ok“.
- T-Push-2: Fake mit Exit 1 → Exit-Code des Befehls ist ≠ 0, Fehler wird geloggt, keine Ausnahme.
- T-Push-3: `opencode` fehlt im `PATH` → Exit 2 mit klarer Meldung.
- T-Push-4: Ohne `--warten` kehrt der Befehl vor dem Fake-Ende zurück (Fake schläft kurz), mit `--warten` wartet er (Laufzeit ≥ Schwelle).
- **Spike (manuell, im Aufgaben-Log dokumentieren):** beschäftigte Session anstoßen → Verhalten beobachten; Ergebnis in `README.md` beschreiben (Einreihung vs. Abbruch), ggf. auf `session.prompt` mit `delivery: queue` umstellen.

**Abhängigkeiten:** keine (P5/P6 nutzen den Helfer).

---

## P4 – Wache (AK-5, T4–T6)

**Ziel:** `session.py wache [--frist SEKUNDEN] [--ttl SEKUNDEN]` meldet Heartbeat älter als Frist, ungelesene Nachricht älter als Frist, Sperre älter als TTL, Statusabfrage ohne Antwort; Ausgabe mit Session, Grund, Alter; Exit-Code signalisiert Auffälligkeiten (`EXIT_AUFFAELLIG = 6`).

**Dateien:** `definitions/tools/session.py` (`wache_pruefen`, `cmd_wache`, Parser, Exit-Konstante), `definitions/tools/tests/test_master_worker.py`.

**Testfälle:**
- T4: Heartbeat einer lebenden Session älter als `--frist` (Fake-Uhr) → Auffälligkeit „Heartbeat alt (…)“.
- T5: Ungelesene Statusabfrage im Postfach älter als Frist → Auffälligkeit; junge Nachricht → keine.
- T6: Aufgaben-Sperre mit `erneuert` älter als `--ttl` → Auffälligkeit.
- T-Wache-4: Statusabfrage ohne zugehörige `antwort` (bezug) älter als Frist → Auffälligkeit „Statusabfrage ohne Antwort“.
- T-Wache-5: `--frist` überschreibt die 10 Minuten; beendete Sessions und beendete Sperren zählen nicht; Exit 0 ohne Auffälligkeit, Exit 6 mit mindestens einer.

**Abhängigkeiten:** P1 (Nachrichtenfelder), P2 (Registry-Felder tolerant).

---

## P5 – Eskalation (AK-6, T7)

**Ziel:** Eskalationsstufen auf Auffälligkeiten: Stufe 1 erneut anstoßen (Push), Stufe 2 unterbrechen (`opencode api session.interrupt`), Stufe 3 Telegram an die Projektleitung (ohne Konfiguration nur Hinweis in der Ausgabe). Jede Stufe wird im Session-Log protokolliert.

**Dateien:** `definitions/tools/session.py` (`unterbreche_session`, `eskaliere`, `cmd_eskalation`, Parser), `definitions/tools/tests/test_master_worker.py`.

**Testfälle:**
- T7a: Keine Reaktion → Stufe 1 ruft Push (Fake) und loggt „Eskalation Stufe 1“.
- T7b: Weiter keine Reaktion → Stufe 2 ruft `opencode api session.interrupt --param sessionID=…` (Fake) und loggt Stufe 2.
- T7c: Stufe 3 ruft `tools/telegram_send.py` nur bei vorhandener `config.json`; ohne Konfiguration erscheint ein Hinweis in der Ausgabe, Exit bleibt definiert.
- T7d: Jede Stufe ist idempotent pro Lauf (kein doppelter Log-Eintrag) und überspringt bereits erreichte Stufen.

**Abhängigkeiten:** P3 (Push), P4 (Auffälligkeiten).

---

## P6 – Automationen (AK-4, T8)

**Ziel:** Pro Worker eine Automation (10 Minuten) für die Kanalprüfung; Master-Wache-Automation; idempotent (keine Duplikate); beim Beenden des Workers entfernt/pausiert.

**Dateien:** `definitions/tools/session.py` (`automation_einrichten`, `automation_entfernen`, `cmd_automation`, Aufruf in `cmd_ende`), `definitions/tools/tests/test_master_worker.py`.

**Testfälle:**
- T8a: `automation einrichten` ruft `experimental.automation.create` genau einmal mit `trigger {type: every, every: "10 minutes"}` und Prompt-Action (Kanalprüfung: Postfach lesen, Status an Master melden) auf.
- T8b: Zweiter Aufruf findet die bestehende Automation über `experimental.automation.list` (Name `kanalpruefung:<ID>`) und legt keine neue an (idempotent).
- T8c: `ende` pausiert/entfernt die eigene Automation des Workers.
- T8d: `automation wache` legt für die Master-Session die Wache-Automation (Prompt: `wache` ausführen) an; ohne Server/`opencode` → Exit 2, nichts geschrieben.

**Abhängigkeiten:** P3 (opencode-Aufruf-Helfer).

---

## P7 – Regeln (AK-7, T9)

**Ziel:** `AGENTS.md` und `definitions/AGENTS.md` enthalten byte-identisch den Abschnitt „Master-Worker-Koordination“: Worker lesen das Postfach bei Rundenstart/-ende, nach jedem Subagenten und vor `claim`/`release`; Statusabfragen werden nie ignoriert; Subagenten werden mit `session.py unter` eingetragen; Blockaden werden sofort gemeldet. Der Abschnitt wird mit A50 („Session-Koordination“) zusammengeführt, nicht doppelt angelegt.

**Dateien:** `definitions/AGENTS.md`, `AGENTS.md` (byte-identisch), `definitions/app/tests/test_agents_regel_session.py` (A50-Datei erweitern) bzw. `test_agents_regel.py`.

**Testfälle:**
- T9a: Abschnitt „Master-Worker-Koordination“ existiert in beiden Dateien und enthält die Pflichtpunkte (Postfach-Zeitpunkte, Statusabfrage-Pflicht, `unter`, Blockade-Meldung).
- T9b: `sha256(AGENTS.md) == sha256(definitions/AGENTS.md)`.
- T9c: Kein doppelter Regelblock („Session-Koordination“ und „Master-Worker-Koordination“ in einem Abschnitt).

**Abhängigkeiten:** A50-Merge (gleiche Dateien!) – erst nach dem A50-Merge einplanen, sonst Konflikt.

---

## P8 – App (AK-8)

**Ziel:** Der Sessions-Reiter zeigt Arbeitsstatus, Aufgabe, Tätigkeit, Subagenten und ungelesene Nachrichten; ein Worker in Auffälligkeit ist sichtbar markiert.

**Dateien:** `definitions/app/sessions_api.py`, `definitions/app/static/js/sessions.js`, `definitions/app/tests/test_sessions_api.py`, `definitions/app/tests/test_sessions_ui.py`.

**Testfälle:**
- T-App-1: API-Eintrag enthält `arbeitsstatus`, `aufgabe`, `taetigkeit`, `unter_agenten_anzahl`, `ungelesene_nachrichten`, `letzte_antwort`; alte Registry ohne Felder → Defaults.
- T-App-2: Auffällige Session (Heartbeat älter als Frist) trägt eine Markierung (`auffaellig: true` + Grund) im API-Ergebnis.
- T-App-3: UI rendert die neuen Spalten/Felder und die Markierung (bestehendes UI-Testmuster).

**Abhängigkeiten:** P2, P4.

---

## P9 – Doku & Abschluss (AK-10)

**Ziel:** Doku aktualisiert, Spiegel erzeugt, Root-Suite und `definitions/verify.sh` grün, Stand committed und gepusht.

**Dateien:** `README.md`, `definitions/README.md` (Kanal, Push, Fristen, Eskalation, Automation), `wissen/features/session-kommunikation.md` (Zugehörige Aufgaben), `wissen/log.md`.

**Schritte:**
1. `bash definitions/setup.sh . --force` (Spiegel `tools/`, `AGENTS.md`, `.opencode/`).
2. `python3 -m pytest -q` (Root-Suite) und `bash definitions/verify.sh` grün.
3. Graph aktualisieren: `graphify update .`.
4. Commit + Push (Sicherungs-Push nach grünen Tests).

**Abhängigkeiten:** alle Pakete.

---

## Reihenfolge & Parallelisierung

- **Welle 1 (parallel):** P1 · P3 · P7 (P7 nur nach A50-Merge).
- **Welle 2:** P2 (nach P1) · P4 (nach P1).
- **Welle 3 (parallel):** P5 (nach P3+P4) · P6 (nach P3) · P8 (nach P2+P4).
- **Welle 4:** P9.

**Konflikt-Hinweis:** A50 ändert ebenfalls `AGENTS.md`/`definitions/AGENTS.md` – P7 erst nach dessen Merge. `definitions/tools/session.py` und die Testdateien sind innerhalb dieser Aufgabe paketweise nacheinander dran (gleiche Datei), parallele Bearbeitung nur über Disjoint-Pakete (P1/P2 in session.py, P3/P6 in session.py, P4/P5 in session.py) → Pakete derselben Datei sequenziell umsetzen.

- 2026-12-13 08:12 (PM): Session `ses_d92370a84ffeTQn51g02MOuwk7` geschlossen (pausiert/idle) – Neustart nach dem A50-Merge gemeinsam mit der Projektleitung.
- 2026-12-13 12:04 (PM): Neue Worker-Session `ses_d90b6854affe7PKJ13Pk8fvf2x` („A54 – Master-Worker-Protokoll") registriert und Aufgabe geclaimt. Parallelphase zum zentralen Lauf A56+A57 (Master-Anordnung): nur Planung, keine Schreibzugriffe auf `definitions/tools/*`, `tools/*`, `app/*`, `AGENTS.md`/`README`, keine Tests, kein setup.sh/Commit/Push bis zur Master-Freigabe nach grünem Zentral-Lauf.

# Ist-Abgleich Feinplan P1–P9 (2026-12-13, planner, nur lesend)

**Basis:** `main` mit Sicherungspunkt `c5de91e` (A39/A50/A54/A56/A57) + A56-Fix `07b21ad` + A57 `101bdcc`/`5060b23`. A50-Merge in `main` enthalten (`879f635`, `c3a06fc`, Merge `1ed144d`) → P7-Abhängigkeit erfüllt. Spiegel `tools/` für alle A54-Dateien byte-identisch zu `definitions/` (cmp, planner). Keine Tests ausgeführt, keine Datei geschrieben (planner).

| Paket | Status | Beweis (Ist-Stand) | Nächster Schritt |
|---|---|---|---|
| P1 Nachrichtenprotokoll | vorhanden | `definitions/tools/session.py:130` `NACHRICHT_FELDER`, `:1373` `sende_nachricht` (Felder `:1436-1447`), Anzeige `:1758/:1773-1784`, CLI `:1901-1907`; Tests `test_postfach.py:494,522,549,576` | Regression (T10) im zentralen Lauf |
| P2 Statusmodell | vorhanden | `session.py:65-82` `REGISTRY_FELDER`, `:92` `ARBEITSSTATUS_WERTE`, `:502-505` Defaults, `:1259` claim, `:1277` release, `:1291` arbeitsstatus, `:747-763` status, `:1663-1665` `letzte_antwort`; Tests `test_status_protokoll.py:58-177` | Regression (T10) |
| P3 Push | vorhanden, Plan-Text korrigiert | `definitions/tools/session_master_worker.py:296-325` `push_anstossen`, argv `:308` positional `run --session <ID> <Text>`, `--warten` `:310`, Hintergrund `:318`; `cmd_push` `session.py:1311`; Test `test_master_worker.py:154-168` | T-Push-1-Text im Plan korrigiert (s. o.); Spike-Beleg s. offene Punkte |
| P4 Wache | vorhanden | `session_master_worker.py:160-268` `pruefe`, `:270` `formatiere`; `session.py:1318-1328` `cmd_wache`, `EXIT_AUFFAELLIG=6` `:59`, Parser `:1971-1983`; Tests `test_master_worker.py:212-307`, `test_session_master_worker.py:115-197` | Regression (T10) |
| P5 Eskalation | teilweise | `session_master_worker.py:370-396` `eskaliere`, `:331-346` `unterbreche_session` (`session.interrupt`), `:354-367` Telegram; `session.py:1331` `cmd_eskaliere`; Tests `test_master_worker.py:313-368`, `test_session_master_worker.py:258-303` | **T7d fehlt** (s. u., Q2) |
| P6 Automationen | teilweise | `session_master_worker.py:435` `automationen`, `:447` `_finde_automation`, `:454-482` `automation_einrichten`, `:485-502` `automation_entfernen`; `ende`-Hook `session.py:640-661`; `cmd_automation:1338-1349`; Tests `test_master_worker.py:370-435`, `test_session_master_worker.py:305-360` | **T8d fehlt**: kein Subcommand `automation wache` (Parser nur `einrichten`/`entfernen`, `session.py:2004-2023`) |
| P7 Regeln | teilweise/abweichend | Beide `AGENTS.md` byte-identisch (sha256 `8b6b2b5f…`), Abschnitt „Master-Worker-Koordination" `AGENTS.md:45`, „Session-Koordination" `:101`; A50-Test `test_agents_regel_session.py:19,44-86` (TITEL nur „Session-Koordination", `t5d` verlangt sie als letzten Abschnitt) | **T9a/T9c fehlen**; Merge-Entscheidung Q1, dann Tests, dann ggf. AGENTS.md |
| P8 App | vorhanden | `definitions/app/sessions_api.py:198,212-221,238-245,262-289`, `sessions.js:143-149,163-173`; Tests `test_sessions_api.py:521-568`, `test_sessions_ui.py:273-289` | Regression (T10) |
| P9 Doku & Abschluss | teilweise | `README.md:314-323`, `definitions/README.md:94-107` dokumentieren Kanal/Push/Frist/Eskalation/Automation; `wissen/features/session-kommunikation.md:43` listet A54 (Feature-Status `:6` noch „offen"); `wissen/log.md` ohne A54-Eintrag | Nach allen Paketen: Spiegel, Root-Suite + `verify.sh`, Graph, Log, Koordinations-Commit (A54-P9) |

## Offene Punkte (nach Master-Freigabe, TDD)

- [x] **P3-Spike belegen:** `definitions/README.md:107` behauptet Einreihung (`delivery: queue`), der Code übergibt aber kein `delivery` (positional via `opencode run`). Spike-Ergebnis im Aufgaben-Log nachtragen oder README-Behauptung präzisieren (bei beschäftigter Session: Einreihung vs. Abbruch beobachten/dokumentieren, AK-3). Erledigt 2026-12-13: Spike an dedizierter Wegwerf-Session (`ses_d90334d0cffezaTF2r71IWom6k`, danach per `session.remove` gelöscht/404) — Push blieb in der Inbox und wurde 17 ms nach Turn-Abschluss zugestellt, laufender Turn vollständig ohne Abbruch (**Einreihung**). Beide READMEs präzisiert (kein `delivery`-Parameter im Run-Pfad; `session.prompt` delivery queue/steer nur als API-Alternative, Default steer), lokal committed `038ab3e`.
- [x] **P5-T7d (Q2 entschieden 2026-12-13 — verbindlich):** Test-first umsetzen (Red → Green → Refactor, erst nach Master-Freigabe): Skip bereits erreichter Eskalationsstufen — zweiter Lauf derselben Stufe ohne doppelten Log-Eintrag; Stufe 2 nach erreichter Stufe 1 ohne erneuten Push. Keine Alternative mehr (manuelle Stufenwahl per `--stufe` bleibt Eingabe, ersetzt T7d nicht). Erledigt 2026-12-13: Marker `sessions/<id>/eskalation.json` (analog Automation-Marker), Stufe ≤ erreicht → Skip ohne Aktion/Log; RED 2 failed → GREEN, Nachbarn `-k p5/t7d` 10 passed (coder+tester), lokal committed `b7b92bd`.
- [x] **P6-T8d:** Test-first für `automation wache` (Master-Session, Name `wache:master`, `WACHE_PROMPT`; ohne Server/`opencode` → Exit 2, nichts geschrieben), dann Subcommand im Parser + `cmd_automation`. Durch AK-4 klar gefordert, kein Blocker. Erledigt 2026-12-13: Helper `automation_wache` (delegiert an `automation_einrichten`, idempotent), TDD RED 5 failed → GREEN 5 passed, Nachbarn `-k p6` 14 passed (coder+tester), lokal committed `8c11cd3`.
- [x] **P7 (Q1 entschieden 2026-12-13, Option b — zusammenführen):** „Session-Koordination" und „Master-Worker-Koordination" in beiden `AGENTS.md` zu **einem** Abschnitt vereinen (alle Pflichtpunkte beider Abschnitte erhalten, kein doppelter/unklarer Regelblock) → A50-Test `test_agents_regel_session.py` (`t5d`) an Titel/Position des zusammengeführten Abschnitts anpassen → T9a/T9c auf den zusammengeführten Abschnitt ausrichten → T9b über A50-Test (`t5b`, sha256-gleich) absichern. Umsetzung erst nach Master-Freigabe (tabu bis Zentral-Lauf grün), danach frei (A50-Merge ist in `main`). Erledigt 2026-12-13: Abschnitt „Session- & Master-Worker-Koordination" (letzter Abschnitt, 13 Bullets, nur Postfach-Dopplung einmal geführt), t9a/t9c neu, Regel-Tests 18 passed (coder+tester), lokal committed `109c388`.
- [x] **P9:** Feature-Status in `wissen/features/session-kommunikation.md` + Eintrag in `wissen/log.md`, Spiegel via `bash definitions/setup.sh . --force`, Root-Suite + `definitions/verify.sh` (zentrale volle Kette, einmal vor Push), `graphify update .`, Koordinations-Commit der gemeinsamen Dateien durch A54, Push. Erledigt 2026-12-13: Doku lokal committed `76d5852`/`f1896fc` (Spiegel je Paket cmp-geprüft; QMD + Graphify nachgeholt), vorläufiger Zentral-Lauf (verify grün, A58-Überschneidung) danach **designierter Pre-Push-Lauf auf ruhigem Baum grün** (Root-pytest 2234 passed Exit 0, `verify.sh` 9/9 Exit 0, vom Master an den Logs verifiziert), Push nach Master-Freigabe: `9772c14..f1896fc` auf `origin/main`, `ahead 0`.
- [ ] **T10-Regression:** P1/P2/P4/P8 nach Grün des A57-Zentral-Laufs als bestätigt vermerken (keine Parallelvergabe derselben `session.py`).

**Reihenfolge/Parallelisierung (aktualisiert):** `definitions/tools/session.py` sequenziell P1→P2→P3→P4→P5→P6 (gleiche Datei, keine Parallelvergabe); P5+P6 teilen `test_master_worker.py` → ebenfalls sequenziell; P8 app-seitig parallel möglich; P7 isoliert nach Q1; P9 zuletzt. Da P1–P4/P8 bereits vorhanden sind, startet die Umsetzung nach Freigabe faktisch mit P5-T7d bzw. P6-T8d (jeweils Red → Green → Refactor, fokussiert getestet: nur eigener Code + beeinflusste Nachbarn).

# Fragen an die Projektleitung

Q1 (P7): Abschnitte „Session-Koordination" und „Master-Worker-Koordination" zusammenführen oder beide behalten?
> **Antwort (Mensch, 2026-12-13):** Zusammenführen (Option b): beide Abschnitte zu einem Abschnitt vereinen. A50-Test `t5d` entsprechend anpassen (Titel/Position des zusammengeführten Abschnitts), T9a/T9c auf den zusammengeführten Abschnitt ausrichten. Umsetzung in P7 erst nach Master-Freigabe (TABU bis Zentral-Lauf bleibt).
> **Verarbeitet (Worker, 2026-12-13):** Q1-Entscheidung (zusammenführen, Option b) übernommen; Entscheidungslog-Eintrag „A54 Q1 – AGENTS-Abschnitte … zusammenführen" geprüft. P7-offener Punkt unten entsprechend präzisiert (A50-Test `t5d` an Titel/Position anpassen, T9a/T9c darauf ausrichten). Keine Umsetzung vor Master-Freigabe (Parallelphase/Tabu bleibt); Q2 bleibt beim Default (T7d umsetzen).
- **Kontext:** AK-7 verlangt den Master-Worker-Abschnitt „mit A50 zusammengeführt, nicht doppelt angelegt". Ist-Stand: beide Abschnitte existieren getrennt (`AGENTS.md:45` und `:101`, byte-identisch in beiden Dateien); der A50-Test `test_agents_regel_session.py` (`t5d`) verlangt „Session-Koordination" aber als **letzten** Abschnitt — ein Zusammenführen würde diesen Test brechen bzw. seine Anpassung erfordern. T9a/T9c (Test auf „Master-Worker-Koordination") fehlen bislang.
- **Offene Entscheidung:** (a) beide Abschnitte behalten, AK-7/T9c präzisieren (Default, s. u.), oder (b) zu einem Abschnitt zusammenführen und A50-Test `t5d` anpassen.
- **Bis zur Antwort:** P7 bleibt geplant aber unberührt (ohnehin tabu bis Master-Freigabe nach Zentral-Lauf); alle anderen Pakete können unabhängig vorlaufen.
- **Default-Annahme (PM, 2026-12-13):** (a) zwei Abschnitte behalten — A50-Test bleibt gültig, AK-7/T9c werden auf „kein doppelter Regel**block** für dieselbe Pflicht" präzisiert; T9a prüft nur Pflichtpunkte des Master-Worker-Abschnitts.

Q2 (P5): Ist T7d (Skip bereits erreichter Eskalationsstufen) verbindlich?
> **Antwort (Mensch, 2026-12-13):** Ja, verbindlich. T7d wird test-first umgesetzt (Skip bereits erreichter Eskalationsstufen: zweiter Lauf derselben Stufe ohne doppelten Log-Eintrag; Stufe 2 nach erreichter Stufe 1 ohne erneuten Push) — die Default-Annahme ist damit bestätigt. Umsetzung weiterhin erst nach Master-Freigabe (TABU bis Zentral-Lauf bleibt).
> **Verarbeitet (Worker, 2026-12-13):** Q2-Entscheidung (T7d verbindlich, test-first; Default bestätigt) übernommen. P5-offener Punkt unten auf „verbindlich, test-first nach Freigabe" präzisiert (Alternative „manuelle Stufenwahl" gestrichen). Keine Umsetzung vor Master-Freigabe — Parallelphase/Tabu bleibt bis Zentral-Lauf A56+A57 grün.
- **Kontext:** `eskaliere` (`session_master_worker.py:370-396`) kennt keine Skip-Logik für bereits erreichte Stufen und es gibt keinen Test dafür. AK-6 fordert die drei Stufen und Log-Protokollierung, aber keine Idempotenz ausdrücklich.
- **Offene Entscheidung:** T7d test-first umsetzen (z. B. zweiter Lauf Stufe 1 ohne doppelten Log-Eintrag, Stufe 2 nach Stufe 1 ohne erneuten Push) oder bei manueller Stufenwahl per `--stufe` belassen und das dokumentieren.
- **Bis zur Antwort:** P5 gilt als vorhanden (Stufen 1–3 + Tests); T7d ist der einzige offene P5-Punkt und blockiert P6/P9 nicht.
- **Default-Annahme (PM, 2026-12-13):** T7d umsetzen (test-first, minimale Implementierung) — verhindert Doppel-Push/Doppel-Unterbrechung im Automationsbetrieb.

# Aufgaben-Log (A54-Umsetzung ab 2026-12-13)

- 2026-12-13 (PM): Gate erfüllt (`ahead 0` gegen `origin/main` = `9772c14` nach A57-Push; Zentral-Lauf A56+A57 grün). Umsetzung sequenziell gestartet.
- 2026-12-13: **P6-T8d** (`automation wache`) test-first umgesetzt (RED 5 failed → GREEN 5 passed, Nachbarn `-k p6` 14 passed, coder+tester), lokal committed `8c11cd3`.
- 2026-12-13: **P5-T7d** (Skip erreichter Eskalationsstufen, Marker `sessions/<id>/eskalation.json`) test-first umgesetzt (RED 2 failed → GREEN, Nachbarn `-k p5/t7d` 10 passed, coder+tester), lokal committed `b7b92bd`.
- 2026-12-13: **P7** (AGENTS-Abschnitte zu „Session- & Master-Worker-Koordination" vereint, `t5d` angepasst, `t9a`/`t9c` neu) test-first umgesetzt (RED 12 failed → GREEN 18 passed, coder+tester), lokal committed `109c388`.
- 2026-12-13: **P3-Spike**: Push an beschäftigter Wegwerf-Session beobachtet — Nachricht in Inbox eingereiht, 17 ms nach Turn-Ende zugestellt, kein Abbruch (Cleanup: Session entfernt/404). READMEs präzisiert (kein `delivery` im `opencode run`-Pfad), lokal committed `038ab3e`. Damit sind P1–P8 (Ist-Abgleich) abgeschlossen; P9 (Doku-Feinschliff + ein zentraler Lauf vor Push) folgt.
- 2026-12-13: **P9-Doku** lokal committed `76d5852` (Feature-Status „in Umsetzung", `wissen/log.md`, README-Zeile `automation wache`). **Vorläufiger Zentral-Lauf** auf `76d5852` (tester, 1×): Root-`pytest -q` EXIT 1 (`2 failed, 2219 passed` — `test_setup_verteilung` t5b/t13, Fixture-verify „Test-Suite fehlgeschlagen"), `verify.sh` EXIT 0 grün. Ursache der 2 Roten: A58-P2 schrieb/committete **während** des Laufs (`7015f82`; alle vier `log_rotation`-Dateien mtime/Größe geändert, definitions-Testdatei zeitweise 14934 Bytes vs. Spiegel 5976). Gegenprüfung der 2 Tests auf `7015f82`: **2 passed** (90,36 s) — kein A54-Defekt. Gilt nach Master-Anordnung als vorläufig; designierter Pre-Push-Lauf auf ruhigem Baum + Push-Freigabe durch Master ausstehend. Logs: `/tmp/opencode/a54-central-*.log`.
- 2026-12-13: **Abschluss** — Designierter Pre-Push-Lauf auf ruhigem Baum grün (Root-pytest 2234 passed Exit 0, `verify.sh` 9/9 Exit 0, A58-mtimes unverändert; Master-Verifikation). Push-Freigabe durch Master, Push `9772c14..f1896fc` → `origin/main` (`ahead 0`). Aufgabe abgeschlossen, Sperre freigegeben (diese Abschluss-Pflege selbst ist nach dem Push als uncommittete Änderung im Baum, gemeinsam mit den Session-Logs — Sync-Commit durch Master/nächste Session).
