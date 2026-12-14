"""Prüfungen der Detailfelder ``fortsetzung`` und ``archiv`` (A58).

Die App listet aktive Logteile und Archivmonate über ``GET /api/file``; hier
wird die Server-Seite geprüft (Sortierung, Pfadschutz, leere Listen). Die
Darstellung selbst deckt ``test_projekt.py`` ab. Gearbeitet wird ausschließlich
auf der ``bundle``-Kopie unter ``tmp_path``.
"""

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import overview
import server

ENTSCHEIDUNGEN_PFAD = "entscheidungen/log.md"
AUFGABE = "aufgaben/a1.md"
ARCHIV = "archiv"
LOG_TEXT = "# Entscheidungslog\n\n## 2026-11-14: Eintrag\n"


@pytest.fixture()
def client(bundle):
    return server.create_app(bundle).test_client()


def _schreibe(bundle, pfad: str, text: str = LOG_TEXT) -> Path:
    ziel = bundle / pfad
    ziel.parent.mkdir(parents=True, exist_ok=True)
    ziel.write_text(text, encoding="utf-8")
    return ziel


def _fortsetzung(pfad: str = ENTSCHEIDUNGEN_PFAD) -> list[str]:
    return overview.details(pfad)["fortsetzung"]


def _archiv(pfad: str = ENTSCHEIDUNGEN_PFAD) -> list[dict]:
    return overview.details(pfad)["archiv"]


# --- Leere Familien --------------------------------------------------------


def test_details_liefert_beide_felder(bundle, client):
    _schreibe(bundle, ENTSCHEIDUNGEN_PFAD)

    daten = client.get(f"/api/file?path={ENTSCHEIDUNGEN_PFAD}").get_json()

    assert daten["fortsetzung"] == []
    assert daten["archiv"] == []


def test_datei_ohne_log_namen_hat_keine_familie(bundle):
    _schreibe(bundle, "entscheidungen/log-2.md")
    _schreibe(bundle, "entscheidungen/archiv/log-2026-11.md")

    daten = overview.details(AUFGABE)

    assert daten["fortsetzung"] == []
    assert daten["archiv"] == []


def test_familie_bleibt_im_eigenen_ordner(bundle):
    # Der Projekt-Log daneben ist keine Fortsetzung des Entscheidungslogs.
    _schreibe(bundle, ENTSCHEIDUNGEN_PFAD)
    _schreibe(bundle, "log-2.md")

    assert _fortsetzung() == []
    assert overview.details("log.md")["fortsetzung"] == ["log-2.md"]


# --- Aktive Teile ----------------------------------------------------------


def test_fortsetzung_aufsteigend_ohne_angefragte_datei(bundle):
    _schreibe(bundle, ENTSCHEIDUNGEN_PFAD)
    _schreibe(bundle, "entscheidungen/log-10.md")
    _schreibe(bundle, "entscheidungen/log-2.md")
    _schreibe(bundle, "entscheidungen/log-3.md")
    _schreibe(bundle, "entscheidungen/notizen.md")

    assert _fortsetzung() == [
        "entscheidungen/log-2.md",
        "entscheidungen/log-3.md",
        "entscheidungen/log-10.md",
    ]


def test_fortsetzung_von_fortsetzung_enthaelt_teil_eins(bundle):
    _schreibe(bundle, ENTSCHEIDUNGEN_PFAD)
    _schreibe(bundle, "entscheidungen/log-2.md")
    _schreibe(bundle, "entscheidungen/log-3.md")

    assert _fortsetzung("entscheidungen/log-2.md") == [
        "entscheidungen/log.md",
        "entscheidungen/log-3.md",
    ]


def test_fortsetzung_dedupliziert_fuehrende_nullen(bundle):
    # `log-02.md` und `log-2.md` sind derselbe Teil; die kanonische Form gewinnt.
    _schreibe(bundle, ENTSCHEIDUNGEN_PFAD)
    _schreibe(bundle, "entscheidungen/log-02.md")
    _schreibe(bundle, "entscheidungen/log-2.md")

    assert _fortsetzung() == ["entscheidungen/log-2.md"]


# --- Archivteile -----------------------------------------------------------


def test_archiv_monat_und_teil_aufsteigend(bundle):
    _schreibe(bundle, ENTSCHEIDUNGEN_PFAD)
    _schreibe(bundle, "entscheidungen/archiv/log-2026-12.md")
    _schreibe(bundle, "entscheidungen/archiv/log-2026-11-2.md")
    _schreibe(bundle, "entscheidungen/archiv/log-2026-11.md")

    assert _archiv() == [
        {
            "monat": "2026-11",
            "teil": 1,
            "pfad": "entscheidungen/archiv/log-2026-11.md",
        },
        {
            "monat": "2026-11",
            "teil": 2,
            "pfad": "entscheidungen/archiv/log-2026-11-2.md",
        },
        {
            "monat": "2026-12",
            "teil": 1,
            "pfad": "entscheidungen/archiv/log-2026-12.md",
        },
    ]


def test_archiv_ignoriert_fremde_namen(bundle):
    _schreibe(bundle, ENTSCHEIDUNGEN_PFAD)
    _schreibe(bundle, "entscheidungen/archiv/log-2026-11-notizen.md")
    _schreibe(bundle, "entscheidungen/archiv/notizen.md")

    assert _archiv() == []


def test_archiv_ignoriert_datumssuffix_als_teil(bundle):
    # `log-2026-11-01.md` ist kein Teil 1 von 2026-11 (Teilmuster ohne `01`).
    _schreibe(bundle, ENTSCHEIDUNGEN_PFAD)
    _schreibe(bundle, "entscheidungen/archiv/log-2026-11-01.md")

    assert _archiv() == []


def test_archivordner_wird_schreibweisenunabhaengig_gefunden(bundle):
    # Der Schreibschutz (okf_bundle.ist_archiv) vergleicht `casefold`; die
    # Leseseite muss mitziehen, sonst wäre `Archiv/` gesperrt, aber unsichtbar.
    _schreibe(bundle, ENTSCHEIDUNGEN_PFAD)
    _schreibe(bundle, "entscheidungen/Archiv/log-2026-11.md")

    assert _archiv() == [
        {
            "monat": "2026-11",
            "teil": 1,
            "pfad": "entscheidungen/Archiv/log-2026-11.md",
        }
    ]
    assert overview.details(ENTSCHEIDUNGEN_PFAD)["archiv"][0]["pfad"] == (
        "entscheidungen/Archiv/log-2026-11.md"
    )



# --- Pfadschutz ------------------------------------------------------------


def test_fortsetzung_ueberspringt_pfadausbruch(bundle, tmp_path):
    _schreibe(bundle, ENTSCHEIDUNGEN_PFAD)
    aussen = tmp_path / "aussen.md"
    aussen.write_text(LOG_TEXT, encoding="utf-8")
    os.symlink(aussen, bundle / "entscheidungen" / "log-2.md")

    assert _fortsetzung() == []


def test_archiv_ueberspringt_pfadausbruch(bundle, tmp_path):
    _schreibe(bundle, ENTSCHEIDUNGEN_PFAD)
    aussen = tmp_path / "aussen.md"
    aussen.write_text(LOG_TEXT, encoding="utf-8")
    archiv = bundle / "entscheidungen" / "archiv"
    archiv.mkdir(parents=True)
    os.symlink(aussen, archiv / "log-2026-11.md")

    assert _archiv() == []


def test_archiv_symlink_nach_aussen_wird_nicht_gelesen(bundle, tmp_path, monkeypatch):
    # Der Archivordner selbst zeigt nach außen: Er darf gar nicht erst gelistet
    # werden (kein Zugriff auf das externe Verzeichnis).
    _schreibe(bundle, ENTSCHEIDUNGEN_PFAD)
    aussen = tmp_path / "aussen"
    aussen.mkdir()
    (aussen / "log-2026-11.md").write_text(LOG_TEXT, encoding="utf-8")
    (aussen / "marker").write_text("extern", encoding="utf-8")
    os.symlink(aussen, bundle / "entscheidungen" / "archiv")

    gelesen = []
    echt = overview._md_dateien

    def spion(ordner):
        gelesen.append(ordner)
        return echt(ordner)

    monkeypatch.setattr(overview, "_md_dateien", spion)

    assert _archiv() == []
    # Gelistet wird nur der Elternordner (aktive Teile), nie der Archivordner.
    assert [ordner for ordner in gelesen if ordner.name == ARCHIV] == []


# --- A58-Nachlauf: Archiv sichtbar, aber schreibgeschützt ------------------


def test_archivdatei_erscheint_in_der_liste(bundle, client):
    _schreibe(bundle, ENTSCHEIDUNGEN_PFAD)
    _schreibe(bundle, "entscheidungen/archiv/log-2026-11.md")

    pfade = [eintrag["path"] for eintrag in client.get("/api/overview").get_json()]

    # Die Pfadregel sperrt Schreibwege, nicht die Übersicht (kein stilles Verstecken).
    assert "entscheidungen/archiv/log-2026-11.md" in pfade
    # Die namensbasierte Filterung bleibt unverändert (``log.md`` fehlt weiterhin).
    assert ENTSCHEIDUNGEN_PFAD not in pfade


def test_archivdatei_details_sind_schreibgeschuetzt(bundle):
    _schreibe(bundle, ENTSCHEIDUNGEN_PFAD)
    _schreibe(bundle, "entscheidungen/archiv/log-2026-11.md")

    assert overview.details("entscheidungen/archiv/log-2026-11.md")["schreibgeschuetzt"] is True
    assert overview.details(ENTSCHEIDUNGEN_PFAD)["schreibgeschuetzt"] is True


def test_normale_datei_bleibt_in_der_liste_schreibbar(bundle):
    # Kontrollprobe: Die Pfadregel darf normale Dateien nicht mitnehmen.
    _schreibe(bundle, AUFGABE, "---\ntype: Task\ntitle: \"A1: Test\"\n---\n\n# Ziel\n")

    pfade = [eintrag["path"] for eintrag in overview.liste()]

    assert AUFGABE in pfade
    assert overview.details(AUFGABE)["schreibgeschuetzt"] is False
