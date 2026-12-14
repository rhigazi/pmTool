# OKF-Pflege

Zweck: Das OKF-Bundle `wissen/` bleibt auffindbar und ehrlich — Log-Formate, Dokumentationspflichten und die Zuständigkeit für Status und Phasen.

## Formate

- Entscheidungslog `wissen/entscheidungen/log.md`: je Eintrag die Überschrift `## YYYY-MM-DD: Titel` sowie die beiden Pflichtfelder **Entscheidung** und **Begründung**. Jede getroffene Entscheidung kommt hinein, auch dokumentierte Standardannahmen.
- Projekt-Log `wissen/log.md`: jede Umsetzung als Append-Eintrag unter dem Tagesdatum.
- `wissen/features.md`: jede umgesetzte Funktion mit Verweis auf ihre User Story und ihre Aufgaben.

## Dokumentationspflicht

Zu jedem Punkt in `wissen/features.md` gehören Aufgaben-Dateien in `wissen/aufgaben/` mit Ziel, Akzeptanzkriterien, Kontext und betroffenen Dateien — so, dass ein `coder` sie ohne Rückfrage abarbeiten kann. Nach Änderungen an `wissen/` den QMD-Index auffrischen (siehe [wissen-und-code-navigation.md](wissen-und-code-navigation.md)).

## Status und Phasen

`task_status`, `phase` und `aktuell` ändern nur die Master-Session (PM) und der `documenter`; alle anderen Rollen melden ihren Stand zurück, statt Felder zu setzen. Keine sensiblen Daten (API-Keys, Passwörter, Tokens) im Bundle ablegen.
