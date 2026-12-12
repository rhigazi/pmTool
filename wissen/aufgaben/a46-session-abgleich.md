---
type: Task
title: "A46: Lebendigkeitsprüfung und Start-Abgleich"
description: Tote Sessions zuverlässig erkennen (PID + Startzeit + Boot-ID, Heartbeat nur weich) und ihre Sperren beim Start, vor jedem Claim und periodisch freigeben.
task_status: abgeschlossen
phase: 8 Abgeschlossen
priority: hoch
assigned_to: tester
feature: /features/session-kommunikation.md
welle: wellen/w3.md
owner: ai
aktuell: ""
freigabe: true
---

# Ziel

Die Kernanforderung der Projektleitung: **„Das System darf auf keinen Fall Dateien gesperrt halten, obwohl es die Sessions überhaupt nicht mehr gibt."** Nach jedem Neustart muss zuerst ermittelt werden, welche Sessions wirklich laufen, und die Zuordnung von Sperren zu lebenden Sessions muss stimmen.

Lebendigkeit wird deshalb **nicht** am Heartbeat allein entschieden (ein langer Coder-Lauf ohne PM-Heartbeat wäre sonst fälschlich „tot"): Eine Session lebt, wenn der **PID existiert**, die **Prozess-Startzeit** zu dem gespeicherten Wert passt und die **Container-Boot-ID** gleich ist. Der Heartbeat ist nur ein weiches Signal für „hängt, lebt aber". Der Abgleich (`session.py aufraeumen`) läuft beim Start jeder Session, vor jedem Claim und periodisch (z. B. durch den App-Server) unter einer eigenen `aufraeumen.lock`.

# Akzeptanzkriterien

- **AK-1 (reine Funktion):** `ist_lebendig(eintrag, probe, jetzt)` ist eine reine, vollständig testbare Funktion; die Umgebungsprobe (PID existiert, Startzeit, Boot-ID) wird injiziert – Tests brauchen keine echten Prozesse.
- **AK-2 (Tot-Kriterien):** Tot = PID fehlt **oder** Startzeit weicht ab **oder** Boot-ID weicht ab. Ein alter/fehlender Heartbeat allein macht **nie** tot; ein frischer Heartbeat allein macht **nie** lebendig.
- **AK-3 (Aufräumen):** `aufraeumen` markiert tote Sessions als `verwaist`, gibt **alle** Sperren frei, deren Halter die Session ist (Aufgaben- und Datei-Sperren), schreibt je Freigabe eine Log-Zeile und entfernt die Registry-Datei danach (Historie bleibt im Log).
- **AK-4 (Automatik):** Der Abgleich läuft automatisch bei `session.py start` und vor jedem `claim`; zusätzlich ist er als periodischer Server-Aufruf verdrahtet (Intervall konfigurierbar, Default 60 s, best effort).
- **AK-5 (Nie lebende brechen):** Eine lebende Session behält ihre Sperre – auch bei zwei Stunden altem Heartbeat (Test mit injizierter Probe).
- **AK-6 (PID-Wiederverwendung/Neustart):** Gleiche PID, andere Startzeit → tot. Container-Neustart (gleiche PIDs, andere Boot-ID) → alle alten Einträge tot.
- **AK-7 (Nebenläufigkeit):** Zwei gleichzeitige Abgleiche: `aufraeumen.lock` per `O_EXCL` + Lease – genau einer arbeitet, der andere endet sauber (Exit 0, „läuft bereits"); keine Doppel-Freigabe.
- **AK-8 (Idempotenz/Absturz):** Ein Abbruch mitten im Aufräumen ist harmlos: der nächste Lauf erkennt bereits freigegebene Sperren und schreibt keine doppelten Log-Zeilen.
- **AK-9 (Verwaiste Reaper-Sperre):** Eine liegen gebliebene `aufraeumen.lock` wird nach Lebendigkeitsprüfung übernommen (nie blind, immer mit Log).
- **AK-10 (Abschluss):** Tests grün, Root-Suite grün, Spiegel erzeugt, Stand committed und gepusht.

# Testfälle (TDD)

Testdateien: `definitions/tools/tests/test_session_abgleich.py` (neu).

- **T1:** Lebende Probe (PID da, Startzeit gleich, Boot-ID gleich), Heartbeat alt → `ist_lebendig` = True.
- **T2:** PID fehlt → False. **T3:** Startzeit anders → False. **T4:** Boot-ID anders → False.
- **T5:** Frischer Heartbeat, aber PID fehlt → False (Heartbeat täuscht nicht).
- **T6:** `aufraeumen` gibt die Sperren einer toten Session frei, loggt je Sperre, Registry-Eintrag verschwindet.
- **T7:** Lebende Session mit Sperre bleibt unangetastet.
- **T8:** Zwei parallele Läufe → ein Log-Satz, keine doppelte Freigabe, beide Exit 0.
- **T9:** Aufräumen zweimal hintereinander → zweiter Lauf ändert nichts (idempotent).
- **T10:** `start` ruft den Abgleich vor der Registrierung auf; `claim` ruft ihn vor der Sperrprüfung auf (Mock dokumentiert die Reihenfolge).

# Betroffene Dateien

`definitions/tools/session.py` (erweitern), `definitions/tools/tests/test_session_abgleich.py` (neu), Spiegel in `tools/`, `definitions/app/server.py` (periodischer Aufruf, falls dort verdrahtet), zugehörige App-Tests.

# Kontext

- Entscheidungen der Projektleitung (2026-12-12): Leichen-Erkennung hat Vorrang; Sessions im PM-System sichtbar; bis zu 10 Sessions im selben Container.
- Design-Konzept siehe [Entscheidungslog](/entscheidungen/log.md) 2026-12-12 und [Feature Session-Kommunikation](/features/session-kommunikation.md).
- Abhängigkeit: baut auf [A45](/aufgaben/a45-session-registry.md) auf (Registry-Format). A49 nutzt die Lebendigkeits-Info für die Anzeige.

# Ergebnisse

- 2026-12-12 (PM): Aufgabe von der Projektleitung beauftragt („lege alle Aufgaben in Welle 3 an"), als A46 angelegt; Planung durch `planner` folgt. Freigabe steht aus (Menschen-Recht).
- 2026-12-12 (coder, `opencode/deepseek-v4.1-flash-free`): **A46-P1 (reine Lebendigkeitsfunktion) umgesetzt** (`Probe`, `ist_lebendig`, `_pid`, `_stimmt_ueberein`) in `definitions/tools/session_abgleich.py` + 6 Tests in `test_session_abgleich.py`. TDD, **6/6 grün**, Spiegel `tools/session_abgleich.py`/`tools/tests/test_session_abgleich.py` identisch. P2–P4 (Aufräumen, `aufraeumen.lock`, Automatik) hängen an A45-P2 und A47-P1 und folgen.
- 2026-12-12 (coder): **A46-P2/P3 umgesetzt** – `aufraeumen(probe, jetzt)` markiert tote Sessions als `verwaist`, gibt ihre Sperren frei (Log je Freigabe, Registry-Datei danach entfernt, idempotent/absturzsicher) und `aufraeumen.lock` mit Lease (300 s), Lebendigkeitsprüfung vor Übernahme, „läuft bereits" für den zweiten Abgleich. Sperrformat bis A47-P1 in `_sperrdateien_der_session` gekapselt (`wissen/sessions/sperren/*.lock` + Registry-Liste). TDD, 10 neue Tests, **176 passed**, Spiegel byte-identisch. A46-P4 (Verdrahtung `start`/Server) und P5 (Abgleich vor Claim) folgen.
- 2026-12-12 (coder): **A46-P4/P5 umgesetzt** – `start` ruft vor der Registrierung `aufraeumen(jetzt=zeit)` auf; `start --dry-run` räumt nicht auf und schreibt nichts. Der Server startet den periodischen Abgleich als Daemon-Thread: Default 60 s, `SESSION_ABGLEICH_INTERVALL` überschreibt, best effort (Fehler → Warnung, kein Abbruch), unter `PYTEST_CURRENT_TEST` gar nicht. `claim` prüft zuerst die Session-ID, ruft dann den Abgleich und erst danach die Sperrprüfung/`O_EXCL`. Nebenbefund behoben: `_raeume_tote_sessions_auf` schreibt beim Markieren unter dem Dateistamm (kein zweiter Registry-Dateiname bei abweichendem `id`-Feld). TDD, 9 neue Tests, **96 Tests** in den vier relevanten Dateien grün, Root-Suite **1978 passed** (1 umgebungsbedingter Fehlschlag `test_t8` durch einen fremden verschachtelten `pmTool/`-Checkout, mit `--ignore=pmTool` kollektiert alles sauber). Commit 65376ce, gepusht.
- 2026-12-12 (coder): **Review-Rücklauf K1–K4 behoben** – K1: `_raeume_vorher_auf` läuft vor `lade_registry` (kein Fortschreiben toter eigener Einträge); K2: `desktop.main()` startet den Abgleich; K3: ungültiges `SESSION_ABGLEICH_INTERVALL` warnt und fällt auf 60 s; K4: Regressionstest für abweichendes `id`-Feld. 122 relevante Tests grün, Root-Suite 1984 passed (1 umgebungsbedingter `test_t8`). Commits d0d235e, 3bfaa07.
- 2026-12-12 (tester): **Testphase BESTANDEN (Nachprüfung)** – S1–S10 in isolierter Kopie; der Befund S9 („Claim nach `start` → Exit 2 Eintrag ohne id, verwaiste Sperre") ist durch den Halter-PID-Fix behoben: S9/S9d/S9b/S1/S2/S7 nachgeprüft BESTANDEN, 132 fokussierte Tests grün. `verify.sh` in einer Kopie mit `.git`: Exit 0. Echtes Bundle unberührt.
- 2026-12-12 (PM): **A46 abgeschlossen** – Review FREIGEGEBEN (mit K1–K4), Testphase BESTANDEN nach Nachprüfung. Kernfix: Registry-Halter ist der langlebige Ahne (opencode-pty) statt der kurzlebige CLI-Prozess, `aufraeumen` schützt den eigenen Eintrag, Heartbeat-Refresh bei start/claim/release. Commits 65376ce, 1b4ac17, d0d235e, 3bfaa07, 8e46439, 5d37a53 (gepusht). Root-Suite 1994 passed, 1 umgebungsbedingter `test_t8` (fremder `pmTool/`-Checkout).
- 2026-12-12 (coder): **Review-Rücklauf K1–K4 behoben** – K1: `start` räumt jetzt vor dem Lesen der Registry auf (kein Fortschreiben eines toten Eintrags mit alter pid/startzeit/boot_id; Regressionstest in `test_session.py`, der A45-Merge-Test nutzt dafür eine lebendige Identität). K2: Desktop-Modus ruft `server._starte_abgleich()` auf (+ Test in `test_desktop.py`). K3: ungültige/nicht positive `SESSION_ABGLEICH_INTERVALL`-Werte warnen auf stderr und fallen auf 60 s zurück (parametrisierter Test „abc"/„0"/„-5"). K4: Regressionstest für die ID-Stamm-Markierung in `test_session_abgleich.py`. TDD, 4 neue Tests (K4 als Wächter für den bereits behobenen Nebenbefund), **122 Tests** in den fünf relevanten Dateien grün, Spiegel byte-identisch, Root-Suite **1984 passed** (weiterhin nur der umgebungsbedingte `test_t8`-Fehlschlag durch den fremden `pmTool/`-Checkout). Commit d0d235e, gepusht.
- 2026-12-12 (coder): **W-Befund S9 behoben (AK-2, AK-4: lebendige Session gilt nicht mehr fälschlich als tot)** – `halter_pid(parent_map=None)` in `session.py` bestimmt den langlebigen Halter: Ahnenkette hoch, solange der direkte Ahne eine Shell ist (bash, sh, dash, zsh, ksh, fish, …), erster Nicht-Shell-Ahne (real hier: `opencode-pty`), sonst letzter Nicht-init-Ahne; `SESSION_HALTER_PID` (positive, existierende PID) überschreibt, ungültig → Exit 2. `start` schreibt `pid`/`prozess_start`/`boot_id` des Halters (auch bei bestehendem Eintrag und im `heartbeat`), nie mehr die kurzlebige CLI-PID. `aufraeumen(eigene_id=…)` entfernt nie den eigenen Eintrag; `start`, `claim`, `release` und `heartbeat` frischen den eigenen Heartbeat auf. TDD, 10 neue Tests (Halter-PID mit Parent-Map, Selbstschutz, S9-Regression start→claim in zwei Prozessen, Heartbeat nach Claim/Release); `test_t2` altert den Heartbeat für die Belegt-Meldung bewusst, da Claim ihn jetzt auffrischt. **132 Tests** in den fünf relevanten Dateien grün, Spiegel byte-identisch (`cmp`), Root-Suite **1994 passed** (weiterhin nur der umgebungsbedingte `test_t8`-Fehlschlag durch den fremden `pmTool/`-Checkout). Commit 8e46439, gepusht.
