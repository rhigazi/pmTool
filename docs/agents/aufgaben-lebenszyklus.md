# Aufgaben-Lebenszyklus

Zweck: Der Weg einer Aufgabe von der Wahrnehmung bis zum Abschluss — Kennung und Dateiname, Sofort-Push, Freigabe- und Wellen-Gate (UND-Regel), Entzug, Schreibgrenze der KI und der Arbeitsstatus `aktuell:`.

## Ablauf

1. **Wahrnehmen:** Signal `neu` in der App plus `git status` und `wissen/aufgaben/` (Dateiname ohne `aNN-`/`aNN.NNN`-Präfix, `task_status: offen`, `owner: ai`).
2. **Annehmen:** Kennung `A<N>` vergeben, den Titel sofort auf `A<N>: <Titel>` setzen und die Datei auf `a<N>-<slug>.md` umbenennen. Aufgabe und Index-Eintrag danach sofort committen und pushen (**Sofort-Push**), damit ein Container- oder Sitzungs-Reset nichts verliert.
3. **Planen:** Der `planner` zerlegt nach TDD; die Aufgabe erhält den Status `geplant`.
4. **Gate prüfen:** Umsetzung erst nach Freigabe (siehe unten).
5. **Umsetzen:** `coder` → `reviewer` → `tester` → `documenter`; kritische Befunde gehen als Rücklauf an den `coder`.

## Kennung, Titel, Dateiname

- Hauptaufgabe: `A<N>` im Titel, Datei `a<N>-<slug>.md`.
- Unter-Aufgabe (A34): `A{xxx}.{uuu}` im Titel mit drei Ziffern `001`–`999`, Datei `a{xxx}.{uuu}-<slug>.md`; genau eine Ebene, keine Unter-Unter-Aufgaben.
- Die Unter-Kennung vergibt die App beim Anlegen (kleinste freie Nummer); die KI ändert sie nicht und entfernt ein mitgegebenes Präfix (idempotent, kein Doppelpräfix).

## Freigabe- und Wellen-Gate (UND-Regel)

Freigabe setzt ausschließlich die Projektleitung — über die App (`POST /api/freigabe`; der KI-Weg `POST /api/meta` scheitert mit `403`) oder ausdrücklich im Chat. Im Chat-Fall trägt die Master-Session `freigabe: true` ein und protokolliert die Freigabe.

- Gültig ist nur der exakte Wert `freigabe: true`; fehlt das Feld oder weicht es ab, ist die Aufgabe **nicht freigegeben** (fail-closed).
- Vor der Beauftragung eines `coder` prüft die Master-Session beide Gates: Aufgabe **und** – falls eine zugeordnet ist – Welle. Ohne Wellen-Zuordnung genügt die Aufgaben-Freigabe.
- Die Wellen-Freigabe ist der letzte Auslöser: Sie startet die Umsetzung aller zugeordneten, bereits freigegebenen Aufgaben.
- Ein Entzug bricht keine laufende Umsetzung ab, sperrt aber weitere Beauftragungen; über den Rücklauf entscheidet die Master-Session.
- Unter-Aufgaben haben ihre eigene Freigabe; die Eltern-Freigabe ist keine Sammelfreigabe.
- Beispiele: A28 (Aufgaben-Gate), A29 (Entzug), A34 (Unter-Aufgaben).

## Arbeitsstatus `aktuell:`

Bei jeder Beauftragung und jedem Phasenwechsel sofort `task_status`, `phase` und `aktuell: "<Rolle>: <Text>"` in der Aufgaben-Datei fortschreiben (Beispiel: `coder: Umsetzung Paket 2`); bei Abschluss wird `aktuell` geleert. Gültige Rollen: `planner`, `coder`, `reviewer`, `tester`, `documenter`, `PM` — case-insensitiv, mit den Aliassen planer, review, doku, projektmanager und projektleitung. Die App zeigt den Wert als Arbeitsstatus in Übersicht und Detail.

Kurzregeln stehen in der Root-`AGENTS.md`; die Dokumentationspflichten in [okf-pflege.md](okf-pflege.md).
