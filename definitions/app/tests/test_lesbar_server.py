"""A63 P1: ``lesbar``-Signal der Lese-API-Listen.

``/api/overview``, ``/api/aufgaben`` und ``/api/wellen`` liefern je
Listeneintrag ein boolesches ``lesbar``: ``True`` für gelesene Einträge,
``False`` für die Ersatzzeile unlesbarer Dateien. Bestehende Felder inklusive
``hinweis: "nicht lesbar"`` und ``schreibgeschuetzt`` bleiben unverändert.
"""

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import overview
import server

RESERVIERTE = ("index.md", "log.md", "features.md", "aufgaben/index.md")
PFLICHTFELDER_LISTE = {
    "path",
    "typ",
    "titel",
    "status",
    "owner",
    "zuletzt_geaendert",
    "schreibgeschuetzt",
    "lesbar",
}

GEMISCHTE_DATEIEN = {
    "projekt/feature.md": (
        "---\ntype: Feature\ntitle: Feature X\nstatus: Offen\n---\n\n# Feature\n"
    ),
    "projekt/plan.md": (
        "---\ntype: Plan\ntitle: Plan X\nstatus: Offen\n---\n\n# Plan\n"
    ),
    "projekt/konzept.md": (
        "---\ntype: Concept\ntitle: Konzept X\nstatus: Offen\n---\n\n# Konzept\n"
    ),
    "projekt/playbook.md": (
        "---\ntype: Playbook\ntitle: Playbook X\nstatus: Offen\n---\n\n# Playbook\n"
    ),
    "sessions/tagesplan.md": (
        "---\ntype: Tagesplan\ntitle: Tagesplan\nstatus: Offen\n---\n\n# Tagesplan\n"
    ),
    "notizen/unbekannt.md": (
        "---\ntype: Log\ntitle: Unbekanntes Log\nstatus: Offen\n---\n\n# Log\n"
    ),
    "archiv/log-2026-11.md": (
        "---\ntype: Log\ntitle: Archiv-Log\nstatus: Offen\n---\n\n# Archiv\n"
    ),
}
UNLESBARE_AUFGABE = "aufgaben/kaputt.md"


@pytest.fixture()
def client(bundle):
    return server.create_app(bundle).test_client()


def _schreibe(bundle, pfad: str, text: str) -> Path:
    ziel = bundle / pfad
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text(text, encoding="utf-8")
    return ziel


def _gemischtes_bundle(bundle) -> tuple[set[str], set[str]]:
    for pfad, text in GEMISCHTE_DATEIEN.items():
        _schreibe(bundle, pfad, text)
    kaputt = bundle / UNLESBARE_AUFGABE
    kaputt.parent.mkdir(parents=True, exist_ok=True)
    kaputt.write_bytes(b"\xff\xfe\x00kaputt")

    lesbar = {
        "aufgaben/a1.md",
        "wellen/w1.md",
        *GEMISCHTE_DATEIEN,
    }
    return lesbar, {UNLESBARE_AUFGABE}


def _liste(client, endpunkt: str) -> dict[str, dict]:
    antwort = client.get(endpunkt)
    assert antwort.status_code == 200, antwort.get_data(as_text=True)
    return {eintrag["path"]: eintrag for eintrag in antwort.get_json()}


# --- P1-T1: Gemischte Übersicht trägt lesbar je Eintrag -------------------


def test_p1_t1_gemischte_uebersicht_traegt_lesbar_signal(client, bundle):
    lesbar, unlesbar = _gemischtes_bundle(bundle)

    daten = _liste(client, "/api/overview")

    assert set(daten) == lesbar | unlesbar
    for pfad in lesbar:
        assert daten[pfad]["lesbar"] is True, pfad
    for pfad in unlesbar:
        assert daten[pfad]["lesbar"] is False, pfad
    assert {pfad for pfad, eintrag in daten.items() if not eintrag["lesbar"]} == unlesbar


# --- P1-T2: Aufgaben- und Wellenliste tragen dasselbe Signal --------------


def test_p1_t2_aufgaben_und_wellen_tragen_dasselbe_signal(client, bundle):
    _gemischtes_bundle(bundle)
    uebersicht = _liste(client, "/api/overview")
    aufgaben = _liste(client, "/api/aufgaben")
    wellen = _liste(client, "/api/wellen")

    assert aufgaben["aufgaben/a1.md"]["lesbar"] is True
    assert aufgaben[UNLESBARE_AUFGABE]["lesbar"] is False
    assert wellen["wellen/w1.md"]["lesbar"] is True

    assert aufgaben == {
        pfad: eintrag
        for pfad, eintrag in uebersicht.items()
        if pfad.startswith("aufgaben/")
    }
    assert wellen == {
        pfad: eintrag
        for pfad, eintrag in uebersicht.items()
        if pfad.startswith("wellen/")
    }


# --- P1-T3: Additiv, bestehende Verträge und Sortierung bleiben -----------


def _fixiere_mtimes(bundle, bevorzugt: str) -> None:
    basis = 1_700_000_000
    for datei in bundle.rglob("*.md"):
        os.utime(datei, (basis, basis))
    ziel = bundle / bevorzugt
    os.utime(ziel, (basis + 100, basis + 100))


def test_p1_t3_unlesbarer_eintrag_bleibt_additiv_und_vertrag_stabil(
    client, bundle
):
    _gemischtes_bundle(bundle)
    _fixiere_mtimes(bundle, "notizen/unbekannt.md")

    antwort = client.get("/api/overview")
    assert antwort.status_code == 200, antwort.get_data(as_text=True)
    liste = antwort.get_json()
    daten = {eintrag["path"]: eintrag for eintrag in liste}

    kaputt = daten[UNLESBARE_AUFGABE]
    assert kaputt["hinweis"] == "nicht lesbar"
    assert kaputt["typ"] == "unbekannt"
    assert kaputt["schreibgeschuetzt"] is False
    assert kaputt["lesbar"] is False
    assert set(kaputt) - {"lesbar"} == {
        "path",
        "typ",
        "titel",
        "status",
        "owner",
        "zuletzt_geaendert",
        "hinweis",
        "schreibgeschuetzt",
        "neu",
    }

    archiv = daten["archiv/log-2026-11.md"]
    assert archiv["schreibgeschuetzt"] is True
    assert archiv["lesbar"] is True
    assert set(archiv) - {"lesbar"} == {
        "path",
        "typ",
        "titel",
        "status",
        "owner",
        "zuletzt_geaendert",
        "schreibgeschuetzt",
    }

    assert set(daten).isdisjoint(RESERVIERTE)
    for eintrag in daten.values():
        assert PFLICHTFELDER_LISTE <= set(eintrag)

    pfade = [eintrag["path"] for eintrag in liste]
    assert pfade == ["notizen/unbekannt.md"] + sorted(
        pfad for pfad in pfade if pfad != "notizen/unbekannt.md"
    )


# --- P1-T4: Beide Wege zu _nicht_lesbarer_eintrag -------------------------


@pytest.mark.parametrize(
    ("pfad", "roh"),
    [
        ("notizen/utf8-kaputt.md", b"\xff\xfe\x00kaputt"),
        (
            "notizen/frontmatter-kaputt.md",
            b"---\ntype: Task\ntitle: [kaputt\n---\n\n# Text\n",
        ),
    ],
)
def test_p1_t4_beide_wege_zu_unlesbar_liefern_lesbar_false(
    client, bundle, pfad, roh
):
    ziel = bundle / pfad
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_bytes(roh)

    antwort = client.get("/api/overview")
    assert antwort.status_code == 200, antwort.get_data(as_text=True)
    daten = {eintrag["path"]: eintrag for eintrag in antwort.get_json()}
    assert daten[pfad]["lesbar"] is False
    assert daten[pfad]["hinweis"] == "nicht lesbar"

    direkt = {eintrag["path"]: eintrag for eintrag in overview.liste()}
    assert direkt[pfad]["lesbar"] is False
