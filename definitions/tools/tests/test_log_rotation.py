"""Tests für den Rotationskern (A58 P1): Parser, Zähler, Stichtag, Monate, Anker.

Reine Textfunktionen – es wird nie eine Datei geschrieben. Die Anker-Fälle
spiegeln A38 aus ``definitions/app/static/js/detail.js`` (nur ``[a-z0-9-]``,
max. 80 Zeichen, Fallback ``abschnitt``, Duplikate ``-2``, ``-3`` …).
"""

import sys
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import log_rotation  # noqa: E402


ENTSCHEIDUNGEN = (
    "# Entscheidungslog\n"
    "\n"
    "Format: `## YYYY-MM-DD: Titel` mit Entscheidung und Begründung.\n"
    "\n"
    "## 2026-11-14: Erste Entscheidung\n"
    "- **Entscheidung:** A\n"
    "\n"
    "## 2026-12-13: Zweite Entscheidung\n"
    "- **Entscheidung:** B\n"
)

PROJEKT_LOG = (
    "# Projekt-Log\n"
    "\n"
    "## 2026-11-15\n"
    "- 2026-11-15T10:00:00+00:00 Erster Eintrag\n"
    "\n"
    "## 2026-12-12\n"
    "- 2026-12-12T09:00:00+00:00 Zweiter Eintrag\n"
)


def test_t1_zerlege_entscheidungen_nov_dez():
    kopf, abschnitte = log_rotation.zerlege_log(ENTSCHEIDUNGEN)

    assert kopf == (
        "# Entscheidungslog\n"
        "\n"
        "Format: `## YYYY-MM-DD: Titel` mit Entscheidung und Begründung.\n"
        "\n"
    )
    assert [a["datum"] for a in abschnitte] == ["2026-11-14", "2026-12-13"]
    assert [a["monat"] for a in abschnitte] == ["2026-11", "2026-12"]
    assert abschnitte[0]["text"] == (
        "## 2026-11-14: Erste Entscheidung\n- **Entscheidung:** A\n\n"
    )
    assert abschnitte[1]["text"] == (
        "## 2026-12-13: Zweite Entscheidung\n- **Entscheidung:** B\n"
    )


def test_t2_zerlege_projekt_log_nov_dez():
    kopf, abschnitte = log_rotation.zerlege_log(PROJEKT_LOG)

    assert kopf == "# Projekt-Log\n\n"
    assert [a["datum"] for a in abschnitte] == ["2026-11-15", "2026-12-12"]
    assert [a["monat"] for a in abschnitte] == ["2026-11", "2026-12"]
    assert abschnitte[0]["text"] == (
        "## 2026-11-15\n- 2026-11-15T10:00:00+00:00 Erster Eintrag\n\n"
    )
    assert abschnitte[1]["text"] == (
        "## 2026-12-12\n- 2026-12-12T09:00:00+00:00 Zweiter Eintrag\n"
    )


def test_streutext_gehoert_zum_vorgaenger():
    text = (
        "## 2026-11-14: A\n"
        "Inhalt\n"
        "\n"
        "Streutext ohne Datum\n"
        "\n"
        "## 2026-12-01: B\n"
        "Ende\n"
    )

    kopf, abschnitte = log_rotation.zerlege_log(text)

    assert kopf == ""
    assert abschnitte[0]["text"] == (
        "## 2026-11-14: A\nInhalt\n\nStreutext ohne Datum\n\n"
    )
    assert abschnitte[1]["text"] == "## 2026-12-01: B\nEnde\n"


def test_t4_noop_ohne_datums_h2():
    text = "# Nur Kopf\n\n## Notizen\n- etwas\n### 2026-11-15\n"

    assert log_rotation.zerlege_log(text) == (text, [])
    assert log_rotation.zaehle_eintraege(text) == 0


def test_t4_noop_leere_datei():
    assert log_rotation.zerlege_log("") == ("", [])
    assert log_rotation.zaehle_eintraege("") == 0


def test_crlf_bleibt_byte_identisch():
    text = (
        "# Log\r\n"
        "\r\n"
        "## 2026-11-14: A\r\n"
        "Zeile\r\n"
        "\r\n"
        "## 2026-12-01: B\r\n"
    )

    kopf, abschnitte = log_rotation.zerlege_log(text)

    assert kopf == "# Log\r\n\r\n"
    assert abschnitte[0]["text"] == "## 2026-11-14: A\r\nZeile\r\n\r\n"
    assert abschnitte[1]["text"] == "## 2026-12-01: B\r\n"
    assert kopf + "".join(a["text"] for a in abschnitte) == text


def test_zerlegen_ist_verlustfrei():
    for text in (ENTSCHEIDUNGEN, PROJEKT_LOG, "", "nur text\n"):
        kopf, abschnitte = log_rotation.zerlege_log(text)
        assert kopf + "".join(a["text"] for a in abschnitte) == text


def test_zaehler_nur_datums_h2():
    text = (
        "## 2026-11-14\n"
        "A\n"
        "## Notizen\n"
        "B\n"
        "### 2026-11-15\n"
        "C\n"
        "## 2026-12-01: Titel\n"
        "D\n"
    )

    assert log_rotation.zaehle_eintraege(text) == 2


def test_stichtag_inklusive():
    _, abschnitte = log_rotation.zerlege_log(ENTSCHEIDUNGEN)

    assert [a["datum"] for a in log_rotation.stichtag_filter(abschnitte, "2026-11-30")] == [
        "2026-11-14"
    ]
    assert [
        a["datum"] for a in log_rotation.stichtag_filter(abschnitte, "2026-12-13")
    ] == ["2026-11-14", "2026-12-13"]
    assert log_rotation.stichtag_filter(abschnitte, date(2026, 11, 14)) == [abschnitte[0]]
    assert log_rotation.stichtag_filter(abschnitte, datetime(2026, 11, 13, 23, 59)) == []


def test_gruppiere_nach_monat():
    _, abschnitte = log_rotation.zerlege_log(ENTSCHEIDUNGEN)

    gruppen = log_rotation.gruppiere_nach_monat(abschnitte)

    assert list(gruppen) == ["2026-11", "2026-12"]
    assert gruppen["2026-11"] == [abschnitte[0]]
    assert gruppen["2026-12"] == [abschnitte[1]]


def test_erstelle_anker_umlaute_und_sonderzeichen():
    assert log_rotation.erstelle_anker("Übersicht & Ausblick") == "uebersicht-ausblick"
    assert log_rotation.erstelle_anker("Größe: 100 %") == "groesse-100"
    assert log_rotation.erstelle_anker("Café / naïve") == "cafe-naive"
    assert log_rotation.erstelle_anker("  A58: Log-Archivierung  ") == "a58-log-archivierung"


def test_erstelle_anker_kuerzung_80_ohne_haengenden_bindestrich():
    assert log_rotation.erstelle_anker("a" * 100) == "a" * 80
    assert log_rotation.erstelle_anker("a" * 79 + " b") == "a" * 79
    assert len(log_rotation.erstelle_anker("x" * 200)) == 80


def test_erstelle_anker_fallback():
    assert log_rotation.erstelle_anker("") == "abschnitt"
    assert log_rotation.erstelle_anker("!!! ???") == "abschnitt"
    assert log_rotation.erstelle_anker(None) == "abschnitt"


def test_erstelle_anker_vergabe_duplikate():
    vergabe = log_rotation.erstelle_anker_vergabe()

    assert vergabe("Titel") == "titel"
    assert vergabe("Titel") == "titel-2"
    assert vergabe("Titel") == "titel-3"
    assert vergabe("Anderer Titel") == "anderer-titel"
    assert vergabe("Titel") == "titel-4"
