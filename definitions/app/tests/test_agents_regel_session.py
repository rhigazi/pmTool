"""Tests für die verbindliche Session-Koordinations-Regel (Aufgabe A50-F4).

``definitions/AGENTS.md`` ist die Single Source; ``AGENTS.md`` im Projektwurzel-
verzeichnis ist byte-identisch. Der Abschnitt „Session-Koordination" ist der
letzte Abschnitt und beschreibt den Abgleich, das Claimn vor der Arbeit, die
Halter-Rolle, das Postfach, das Release und den Umgang mit fremden Sperren.

Im verteilten Zielprojekt fehlt ``definitions/AGENTS.md``; dort überspringt
sich dieses Modul selbst.
"""

from pathlib import Path

import pytest

DEFINITIONS = Path(__file__).resolve().parents[2]
QUELLE = DEFINITIONS / "AGENTS.md"
SPIEGEL = DEFINITIONS.parent / "AGENTS.md"
TITEL = "Session-Koordination"

pytestmark = pytest.mark.skipif(
    not (QUELLE.is_file() and SPIEGEL.is_file()),
    reason="AGENTS.md-Paar (definitions/ + Projektwurzel) nur im Definitions-Repo prüfbar",
)

DATEIEN = pytest.mark.parametrize(
    "datei", [QUELLE, SPIEGEL], ids=["definitions", "projekt"]
)


def _abschnitt(text: str, titel: str) -> str:
    """Text eines Markdown-Abschnitts ab ``## <titel>`` bis zum nächsten ``## ``."""
    zeilen = text.splitlines()
    start = next(
        (i for i, zeile in enumerate(zeilen) if zeile.strip() == f"## {titel}"), None
    )
    assert start is not None, f"Abschnitt „{titel}“ fehlt"
    rest = zeilen[start + 1 :]
    ende = next((n for n, zeile in enumerate(rest) if zeile.startswith("## ")), len(rest))
    return "\n".join(rest[:ende])


@DATEIEN
def test_t5_abschnitt_vorhanden(datei):
    text = datei.read_text(encoding="utf-8")

    assert f"## {TITEL}" in text.splitlines()


def test_t5b_beide_regel_dateien_sind_identisch():
    assert SPIEGEL.read_bytes() == QUELLE.read_bytes(), (
        "AGENTS.md und definitions/AGENTS.md müssen byte-identisch sein — "
        "Änderungen in definitions/AGENTS.md vornehmen und spiegeln"
    )


@DATEIEN
def test_t5c_abschnitt_ist_vollstaendig(datei):
    regel = _abschnitt(datei.read_text(encoding="utf-8"), TITEL)

    for stelle in (
        "Start-Abgleich",
        "Claim",
        "Postfach",
        "Release",
        "nie brechen",
        "Sessions",
    ):
        assert stelle in regel, f"{stelle} fehlt im Abschnitt „{TITEL}“ von {datei}"


@DATEIEN
def test_t5d_bestand_erhalten_und_abschnitt_zuletzt(datei):
    text = datei.read_text(encoding="utf-8")
    zeilen = text.splitlines()

    assert "## Code-Stil & Technik" in zeilen
    ueberschriften = [zeile for zeile in zeilen if zeile.startswith("## ")]
    assert ueberschriften[-1] == f"## {TITEL}"


@DATEIEN
def test_t5e_kein_doppelter_abschnitt(datei):
    zeilen = datei.read_text(encoding="utf-8").splitlines()

    assert zeilen.count(f"## {TITEL}") == 1
