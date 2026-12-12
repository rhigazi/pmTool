---
type: Task
title: "A47: Aufgaben-Claim und Release"
description: Aufgaben vorübergehend für eine Arbeitssession sperren (O_EXCL), Datei-Überschneidungen erkennen und Unter-Agenten unter der Sperre der Arbeitssession arbeiten lassen.
task_status: abgeschlossen
phase: 4 Umsetzung
aktuell: ""
priority: hoch
assigned_to: coder
feature: /features/session-kommunikation.md
welle: wellen/w3.md
owner: ai
freigabe: true
---

# Ziel

Zwei Agenten dürfen nie gleichzeitig an derselben Aufgabe bzw. denselben Dateien arbeiten und sich gegenseitig die Arbeit zerstören. A47 führt deshalb eine Sperre je Aufgabe ein: `wissen/aufgaben/.sperren/<aufgabe>.lock`, atomar per `O_EXCL` angelegt, mit Halter, Lease und den betroffenen Dateien. **Halter ist immer die Arbeitssession** (Top-Level, z. B. der PM) – Unter-Agenten werden nur „verliehen" und stehen als `unter_agenten` in der Sperre. So kann keine halbe Agent-Kette eine Sperre verwaisen lassen.

# Akzeptanzkriterien

- **AK-1 (atomare Sperre):** `session.py claim <aufgabe>` legt die Sperrdatei per `O_EXCL` an; Inhalt (JSON): `aufgabe`, `halter`, `rolle`, `unter_agenten`, `seit`, `erneuert`, `ttl_sekunden`, `dateien`. Es gibt keine Lücke zwischen Prüfen und Anlegen.
- **AK-2 (belegt):** Ist die Aufgabe bereits gesperrt, endet der Claim mit Exit 3 und nennt Halter, Heartbeat-Alter und betroffene Dateien; es wird nichts geschrieben.
- **AK-3 (Lease):** `claim --erneuern` (bzw. der Heartbeat der Halter-Session) aktualisiert `erneuert`. Eine abgelaufene TTL macht die Sperre **nicht** automatisch frei: erst prüft der Abgleich aus [A46](/aufgaben/a46-session-abgleich.md), ob der Halter lebt – lebt er, bleibt die Sperre; ist er tot, wird sie freigegeben und neu vergeben. Nie stilles Brechen.
- **AK-4 (Datei-Überschneidung):** Der Claim liest die betroffenen Dateien der Aufgabe (Abschnitt `# Betroffene Dateien`, ersatzweise `dateien:` im Frontmatter), normalisiert die Pfade (`./`, relativ/absolut unter Bundle-Root) und verweigert mit Exit 4 plus Konfliktliste, wenn eine andere gehaltene Sperre dieselbe Datei nennt.
- **AK-5 (Verleih an Unter-Agenten):** `claim <aufgabe> --unter coder` trägt den Unter-Agenten in `unter_agenten` ein; der Halter bleibt die Arbeitssession. `release` darf nur die Halter-Session (oder der Abgleich/Menschen-Kanal).
- **AK-6 (Release):** `release <aufgabe>` löscht die Sperrdatei, aktualisiert Registry und Session-Log (Dauer, Ergebnis, Unter-Agenten).
- **AK-7 (OKF-Isolation):** Sperrdateien sind keine `.md`, werden gitignored und ändern `okf_bundle.scan()` nicht.
- **AK-8 (Nebenläufigkeit):** Zwei parallele Claims auf dieselbe Aufgabe (Prozess-Test): genau einer gewinnt, der andere erhält Exit 3 – kein halber Zustand.
- **AK-9 (Abschluss):** Tests grün, Root-Suite grün, Spiegel erzeugt, Stand committed und gepusht.

# Testfälle (TDD)

Testdateien: `definitions/tools/tests/test_claim.py` (neu).

- **T1:** Freier Claim → Exit 0, Sperrdatei mit allen Feldern, Registry-Sperrliste aktualisiert.
- **T2:** Zweiter Claim → Exit 3, Meldung mit Halter, Datei unverändert.
- **T3:** `--erneuern` ändert nur `erneuert`, nicht `seit`/`halter`.
- **T4:** Abgelaufene TTL + lebender Halter → Claim bleibt verweigert (Exit 3).
- **T5:** Abgelaufene TTL + toter Halter → Abgleich gibt frei, neuer Claim gewinnt.
- **T6 (Konflikt):** Aufgabe A sperrt `definitions/app/static/js/liste.js`, Aufgabe B nennt `./definitions/app/static/js/liste.js` → Exit 4 mit normalisiertem Pfad in der Konfliktliste.
- **T7 (kein Konflikt):** Disjunkte Dateien → beide Claims erlaubt.
- **T8 (Verleih):** `--unter coder` ändert `halter` nicht, ergänzt `unter_agenten`; `release` durch eine andere Session → Exit 5.
- **T9 (Release):** Sperre weg, Registry-Sperrliste leer, eine Log-Zeile.
- **T10 (Scan/gitignore):** `okf_bundle.scan()` unverändert; Sperrdatei wird von Git ignoriert.
- **T11 (parallel):** Zwei Subprozesse claimen gleichzeitig → Summe der Erfolge = 1.

# Betroffene Dateien

`definitions/tools/session.py` (erweitern), `definitions/tools/tests/test_claim.py` (neu), Spiegel in `tools/`, `.gitignore`.

# Kontext

- Entscheidungen der Projektleitung (2026-12-12): Sperren von nicht mehr existierenden Sessions dürfen nicht stehen bleiben; Sessions im PM-System sichtbar.
- Design-Konzept siehe [Entscheidungslog](/entscheidungen/log.md) 2026-12-12 und [Feature Session-Kommunikation](/features/session-kommunikation.md).
- Abhängigkeiten: [A45](/aufgaben/a45-session-registry.md) (Registry), [A46](/aufgaben/a46-session-abgleich.md) (Leichen-Erkennung). A49 zeigt Sperren im App-Reiter; A50 verankert die Claim-Pflicht.

# Ergebnisse

- 2026-12-12 (PM): Aufgabe von der Projektleitung beauftragt („lege alle Aufgaben in Welle 3 an"), als A47 angelegt; Planung durch `planner` folgt. Freigabe steht aus (Menschen-Recht).
- 2026-12-12 (PM): Freigabe liegt vor (Aufgabe und Welle W3 je `freigabe: true`). Start erfolgt isoliert in Git-Worktree `a47-claim` (Basis-Snapshot A45-P3/A46-P2/P3, 41 Session-Tests grün), weil eine parallele Session gleichzeitig an A45/A46/A52 in denselben Dateien arbeitet (Entscheidung der Projektleitung: Worktree). A45-Nachprüfung durch `reviewer` inzwischen BESTANDEN.
- 2026-12-12 (coder, Worktree): `claim`/`release` umgesetzt – O_EXCL-Sperre, Lease/Heartbeat, TTL-Übernahme nur nach Lebendigkeitsprüfung, Dateikonflikt (Exit 4), Verleih `--unter`, Release mit Registry/Log (Exit 5 bei fremder Session), `.gitignore`. TDD `test_claim.py` T1–T11 + 6 Zusatztests.
- 2026-12-12 (reviewer): Erstes Review NACHBESSERUNG (W1: Übernahme abgelaufener Sperren nicht atomar – zwei Claimer konnten beide gewinnen; W2: A46-Reaper sammelt A47-Sperren nicht ein). Nachbesserung durch `coder` (atomare Übernahme per Rename + Re-Check, Temp-Datei + `os.link`, Registry-Bereinigung, Log-Reihenfolge, H1/H3/H4) – **Gegenprüfung: BESTANDEN**; 58 Tests grün (17 Claim + 41 Session/Abgleich), Root-Suite 194 passed (2 deselektierte `verify.sh`-Rekursionstests, umgebungsbedingt). Rest-Hinweise H-1/H-2 (Restfenster im Übernahmemuster, gemeinsame Härtung mit A46/A51), H-5–H-7, W2 (in A50 verankert).
- 2026-12-12 (PM): **Abschluss.** Branch `a47-claim` nach Rebase auf `main` (A45-P3/A46-P2/P3) mit 58 grünen Tests, per Fast-Forward gemergt und gepusht (`a18538d`). Integrationsprobe vorab: 3-Wege-Merge gegen den Hauptbaum-WIP ohne Konflikte, 58 passed. Kein `tester` nötig (reine CLI-Logik, keine App-Oberfläche).
