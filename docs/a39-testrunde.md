---
type: Document
title: "A39 — Prüfschritte der gemeinsamen Testrunde (S1–S16)"
description: Konkrete Schritt-für-Schritt-Liste für die gemeinsame Test- und Abstimmungsrunde mit der Projektleitung (App + CLI), Stand 2026-12-15.
tags: [a39, testrunde, abnahme, pruefschritte]
status: aktuell
---
# Zweck
Vorbereitete Prüfschritte zur verbindlichen Szenarioliste S1–S16 aus [A39](../wissen/aufgaben/a39-testrunde-readme-abschluss.md). Die Runde wird gemeinsam mit der Projektleitung durchgeführt; Befunde kommen mit **Beobachtung / Auswirkung / Vorschlag** in [docs/lueckenliste-a39.md](lueckenliste-a39.md) Abschnitt 1.

# Testumgebung (wichtig)
- **Lesende Prüfungen (S1, S2, S8, S9, S10, S14, S15, S16):** laufende Dev-App `http://localhost:5000` bzw. Dev-Repo.
- **Datenändernde Prüfungen (S3–S7, S11–S13):** ausschließlich in einer **Test-Instanz** (`/content/pmTool-test`, frischer Klon von GitHub, siehe README „Test-Instanz / Abnahme-Instanz“), damit das echte Bundle `wissen/` unverändert bleibt.
- Browser-Konsole bei App-Szenarien offen halten; ein Konsolenfehler ist ein Befund.

# Prüfschritte S1–S16

## S1 — App Start/Übersicht
**Vorbereitung:** App öffnen (`/`), Übersicht abwarten.
**Schritte:**
1. Tagesplan-Block oben prüfen: „Nächster“, „Parallel“, „Blockiert“, Link „Tagesplan-Datei“ und SVG-Diagramm „Abhängigkeiten & Reihenfolge“ sind sichtbar.
2. Filter kombinieren: Status `Offen`, owner `ai`, Welle `ohne Welle`; danach zurücksetzen.
3. Suche mit mehreren Wörtern (z. B. `Tagesplan Master`) und mit Umlaut/ß testen; mit Filtern kombinieren.
**Erwartung:** Treffer konsistent, Filter/Suche kombinierbar, Zurücksetzen leert alles, Tagesplan-Diagramm zeigt Knoten/Kanten und Statusfarben; keine Konsolenfehler.

## S2 — App Detail & Log-Anker
**Schritte:**
1. Eine Aufgabe aus der Übersicht öffnen (Detailansicht mit Frontmatter, Markdown, Status-Knöpfen `Klarung` / `Geschlossen` / `Offen`).
2. Menü „Entscheidungen“ öffnen und einen Eintrag mit Anker-Link anklicken; ebenso einen Link in „Projekt → Log“.
3. Detailseite der Tagesplan-Datei über den Link im Tagesplan-Block öffnen.
**Erwartung:** Detail rendert ohne XSS/Fehler; Anker-Link springt an den konkreten Eintrag (Hervorhebung sichtbar), nicht an den Seitenanfang; Tagesplan-Detail zeigt die Tabelle.

## S3 — App Anlegen (nur Test-Instanz)
**Schritte:**
1. Formular „Aufgabe“ öffnen, Titel ohne `aNN-`-Präfix eingeben (z. B. „Probe Testrunde“), anlegen.
2. Ergebnis in Übersicht/Aufgabenliste prüfen, Datei unter `wissen/aufgaben/` öffnen.
**Erwartung:** Datei `aufgaben/<slug>.md` entsteht mit `owner: ai`, `task_status: offen`; Index-Eintrag vorhanden; Marke „neu“ erscheint; keine Konsolenfehler.

## S4 — App Nachträge (nur Test-Instanz)
**Schritte:**
1. In einer Test-Aufgabe Detail öffnen, Nachtrag mit `Q1`-Bezug als Mensch eintragen.
2. Datei prüfen; anschließend (Worker/Test) Antwort und Quittung ergänzen.
**Erwartung:** Block `> **Nachtrag (Mensch, YYYY-MM-DD):** …` erscheint in der Datei und Detailansicht; Antwort-/Verarbeitet-Kette ist vollständig; bestehende Inhalte bleiben unverändert.

## S5 — Freigabe-Gate
**Schritte:**
1. In der Test-Instanz eine Welle/Aufgabe ohne `freigabe: true` öffnen; Freigabe-Knopf in der App betätigen.
2. Gegenprobe per CLI: `curl -s -o /dev/null -w '%{http_code}\n' -X POST http://localhost:5000/api/meta -H 'Content-Type: application/json' -d '{"path":"aufgaben/<datei>.md","status":"freigabe","wert":true}'`
**Erwartung:** App setzt `freigabe: true`; API-Weg `POST /api/meta` endet mit **403** und ändert die Datei nicht.

## S6 — Wellen-Zuordnung & UND-Gate (nur Test-Instanz)
**Schritte:**
1. Einer Aufgabe eine Welle zuordnen; Welle ohne Wellen-Freigabe prüfen; anschließend Welle über die App freigeben.
2. Aufgabe ohne Wellenzuordnung gegenprüfen.
**Erwartung:** Ohne Wellen-Freigabe sperrt das UND-Gate mit sichtbarem Sperrgrund; nach Wellen-Freigabe ist die Aufgabe frei; ohne Welle genügt die Aufgaben-Freigabe; Zuordnung/Filter aktualisieren sich.

## S7 — Unter-Aufgaben (nur Test-Instanz)
**Schritte:**
1. Detail einer Test-Aufgabe öffnen, „Unter-Aufgabe anlegen“ ausfüllen.
2. Unter-Aufgabe in der Detailansicht und Datei prüfen; Tastaturbedienung (Tab/Fokus) prüfen.
**Erwartung:** Kennung `A{xxx}.{uuu}`, Datei `a{xxx}.{uuu}-<slug>.md`, `welle` geerbt, genau eine Ebene, Tabelle „Unter-Aufgaben (n)“ vollständig; A11y-/Fokusverhalten dokumentieren (bekannte Klammer).

## S8 — Arbeitsstatus
**Schritte:**
1. In der Test-Instanz eine Session registrieren und Arbeitsstatus setzen: `python3 tools/session.py start --session <ID> --rolle coder --name "A39 Probe"`, danach `python3 tools/session.py arbeitsstatus --session <ID> --status arbeitet --taetigkeit "Test S8"`.
2. Übersicht/Detail der zugeordneten Aufgabe öffnen.
**Erwartung:** „Was passiert gerade“ zeigt Rolle + Tätigkeit aus `aktuell`; Status verschwindet nach Leeren/Beenden.

## S9 — Schreibschutz
**Schritte:**
1. Detail einer reservierten Datei (`wissen/log.md`, `wissen/features.md`, `wissen/aufgaben/index.md`) öffnen.
2. Detail einer Archivdatei prüfen; Schreibaktionen und API-Gegenprobe testen.
**Erwartung:** Reservierte Dateien und `archiv/` tragen `schreibgeschuetzt`; Schreib-UI ist ausgeblendet, Hinweis sichtbar; API-Schreibzugriff endet mit 403, Datei unverändert.

## S10 — Sessions-Reiter
**Schritte:**
1. Reiter „Sessions“ öffnen; Einträge, Sperren und Postfach prüfen.
2. Einen falschen Eintrag zur Löschung markieren (Menschen-Kanal) und die Bestätigung/Warnung prüfen.
**Erwartung:** Registry-Einträge, Sperren und ungelesene Nachrichten vollständig sichtbar; Löschmarkierung nur über Menschen-Kanal, bei lebender Session mit Warnung/Bestätigung.

## S11 — Neues Projekt (nur Test-Klon/Test-Ziel)
**Schritte:**
1. In einem Test-Klon mit vorhandenem `wissen/` `bash start.sh --neu` starten; Eingabeaufforderung prüfen.
2. Backup-Verzeichnis und zurückgesetztes `wissen/` kontrollieren.
**Erwartung:** Interaktiver Reset-Vorschlag mit Backup; kein Datenverlust; vorhandenes Backup wird nicht überschrieben; Abbruch/Nein lässt alles unverändert.

## S12 — CLI Sperren (nur Test-Instanz)
**Schritte:**
1. Session A registrieren und Aufgabe claimen: `python3 tools/session.py start --session <A> --rolle coder --name "Probe A"` und `python3 tools/session.py claim <aufgabe> --session <A>`.
2. Session B registrieren und dieselbe Aufgabe claimen; danach Session A freigeben (`release`), Session B erneut claimen.
**Erwartung:** Zweiter Claim endet mit Exit 3 und nennt Halter A; kein Doppel-Claim; nach `release` gelingt Claim B; Datei-Sperren/Release räumen sauber auf.

## S13 — CLI Postfach (nur Test-Instanz)
**Schritte:**
1. `python3 tools/session.py nachricht senden --an <B> --text "Probe S13" --betreff "Test"`; in Session B `postfach lesen`, Nachricht quittieren.
2. `python3 tools/session.py frage melden --aufgabe <stamm> --an <A>` prüfen.
**Erwartung:** Nachricht landet im Postfach mit ID/Art/Bezug; Lesen zeigt sie, Quittieren verschiebt nach gelesen; Frage-Meldung enthält Aufgabe, Anzahl, Detail-Link; `session.py status` zeigt den Zustand.

## S14 — CLI Tagesstart/Plan
**Schritte:**
1. `python3 tools/tagesstart.py --uebersicht` ausführen; Ausgabe prüfen (`--keine-rotation --keine-bereinigung` für reine Sichtprüfung).
2. `python3 tools/tagesplan.py pruefen`, `python3 tools/tagesplan.py naechster`, `python3 tools/tagesplan.py pruefen --json` ausführen.
**Erwartung:** Tagesstart zeigt Log-Größen, Aufgaben, Git und Tagesplan-Kopf; `pruefen` Exit 0 „OK“, `naechster` nennt den ersten offenen Schritt, JSON zweimal byte-identisch; keine unerwarteten Log-Änderungen.

## S15 — Verteilung (frisches Test-Ziel unter `/tmp/opencode/…`)
**Schritte:**
1. Frisches Ziel ohne Wissensgerüst: `bash definitions/setup.sh /tmp/opencode/a39-ziel` und `bash definitions/verify.sh /tmp/opencode/a39-ziel` (erwarteter Gerüst-Hinweis).
2. Frisches Ziel mit Wissensgerüst: `bash definitions/setup.sh --wissen /tmp/opencode/a39-ziel2` und `bash definitions/verify.sh /tmp/opencode/a39-ziel2` → Exit 0.
3. Stichprobe Quelle↔Spiegel: `cmp AGENTS.md definitions/AGENTS.md && cmp docs/agents/aufgaben-lebenszyklus.md definitions/docs/agents/aufgaben-lebenszyklus.md`.
**Erwartung:** Verteilung vollständig, `verify.sh` mit `--wissen` Exit 0, ohne `--wissen` klarer Hinweis; Quelle und Spiegel byte-gleich; kein zweites `app/`.

## S16 — Doku/README
**Schritte:**
1. In einem frischen Klon die README-Befehle aus „Schnellstart“, „Entwicklung & Tests“, „Tagesstart“, „Tagesplan“ und „Neues Projekt einrichten“ Copy-Paste ausführen (ohne destruktive Schritte im echten Projekt).
2. Testzahlen in der README gegen den aktuellen Bestand prüfen (`pytest --collect-only -q` bzw. letzter Volllauf).
**Erwartung:** Befehle laufen wie beschrieben; Zahlen und Status stimmen (zuletzt: Lauf 4 **2590 passed**, `verify.sh` Exit 0; aktuell 1984 App- + 608 Werkzeug-Tests gesammelt); neue Arbeitsweise (Aufgabe einzeln + Push je Aufgabe) und Tagesplan-Diagramm sind beschrieben.

# Befundprotokoll
Jeder Befund in [docs/lueckenliste-a39.md](lueckenliste-a39.md) Abschnitt 1:
- **Szenario:** Sx
- **Beobachtung:** was passiert ist
- **Auswirkung:** warum relevant
- **Vorschlag:** Fix/Folgeaufgabe
- **Priorität:** hoch/mittel/niedrig (Projektleitung)

# Offene Punkte vor/nach der Runde
- **A40-K1** (`-e` statt `-f` in `verify.sh`) und **A40-K4** (`WISSEN_DATEIEN` doppelt gepflegt): Folgeaufgaben nach Bestätigung durch die Projektleitung.
- **A21-Fenster-Smoke:** bleibt Abnahme-Restvermerk (Display-Umgebung nötig).
- **A36-K5, A38-K3, A38-K6:** bewusst offen dokumentiert.
- Nach bestandener Runde: A39 auf `abgeschlossen`, Log/Index/Übergabe aktualisieren, danach Pause.
