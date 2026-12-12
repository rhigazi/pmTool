"""Tests für das Session-CLI ``session.py`` (A45-P1: Registry-Kern).

Alle Tests arbeiten ausschließlich auf ``tmp_path``-Bundles; ``wissen/sessions/``
des echten Bundles wird nie beschrieben. Zeit, Prozess-Startzeit und Boot-ID
werden injiziert (monkeypatch), damit keine echten Prozesse oder Uhrzeiten
gebraucht werden.
"""

import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import session  # noqa: E402

BUNDLE_UMGEBUNG = "BUNDLE_ROOT"
STARTZEIT = "4242.17"
BOOT = "boot-test"


@pytest.fixture
def bundle(tmp_path, monkeypatch):
    """Leeres OKF-Bundle unter ``tmp_path/wissen`` als ``BUNDLE_ROOT``."""
    wurzel = tmp_path / "wissen"
    wurzel.mkdir()
    monkeypatch.setenv(BUNDLE_UMGEBUNG, str(wurzel))
    monkeypatch.setattr(session, "prozess_start", lambda pid: STARTZEIT)
    monkeypatch.setattr(session, "boot_id", lambda: BOOT)
    return wurzel


def _registry(bundle, session_id="abc"):
    return bundle / "sessions" / f"s{session_id}.json"


def _lies(bundle, session_id="abc"):
    return json.loads(_registry(bundle, session_id).read_text(encoding="utf-8"))


def _start(tmp_path, session_id="abc", rolle="PM"):
    return session.main(
        [
            "start",
            "--session",
            session_id,
            "--rolle",
            rolle,
            "--verzeichnis",
            str(tmp_path),
        ]
    )


# --- T1/T2: start legt die Registry mit allen Feldern an --------------------


def test_start_legt_registry_an(bundle, tmp_path):
    assert _start(tmp_path) == session.EXIT_OK

    pfad = _registry(bundle)
    assert pfad.is_file()
    # Laufzeitdatei ist JSON, keine .md (OKF-Scan bleibt unberührt).
    assert not pfad.name.endswith(".md")

    daten = _lies(bundle)
    assert set(daten) == set(session.REGISTRY_FELDER)
    assert len(daten) == 12
    assert daten["id"] == "abc"
    assert daten["rolle"] == "PM"
    assert Path(daten["verzeichnis"]) == tmp_path.resolve()
    assert daten["unter_agenten"] == []
    assert daten["sperren"] == []
    assert daten["markiert_loeschen"] is False


def test_start_setzt_prozessidentitaet(bundle, tmp_path):
    assert _start(tmp_path) == session.EXIT_OK

    daten = _lies(bundle)
    assert daten["pid"] == os.getpid()
    assert daten["prozess_start"] == STARTZEIT
    assert daten["boot_id"] == BOOT
    assert daten["status"] == "aktiv"
    assert daten["gestartet"] == daten["heartbeat"]


# --- T3: fehlende Session-ID ------------------------------------------------


def test_fehlende_session_id(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("OPENCODE_SESSION_ID", raising=False)
    monkeypatch.setenv(BUNDLE_UMGEBUNG, str(tmp_path))

    assert session.main(["start"]) == session.EXIT_EINGABE

    assert "Session-ID" in capsys.readouterr().err
    assert not (tmp_path / "sessions").exists()


# --- T4: Atomarität ---------------------------------------------------------


def test_atomaritaet_bei_os_replace_fehler(bundle, tmp_path, monkeypatch, capsys):
    assert _start(tmp_path) == session.EXIT_OK
    pfad = _registry(bundle)
    vorher = pfad.read_bytes()

    def kein_platz(*args, **kwargs):
        raise OSError(28, "Kein Platz auf dem Gerät")

    monkeypatch.setattr(os, "replace", kein_platz)

    assert _start(tmp_path) == session.EXIT_FEHLER

    # Keine halbe Datei, vorherige Registry unverändert, kein Temp-Rest.
    assert pfad.read_bytes() == vorher
    assert not list((bundle / "sessions").glob(".tmp-*"))

    fehler = capsys.readouterr().err
    assert "Fehler" in fehler
    assert "Traceback" not in fehler


# --- T5: idempotenter start -------------------------------------------------


def test_idempotenter_start(bundle, tmp_path, monkeypatch):
    frueh = datetime(2026, 12, 12, 10, 0, 0, tzinfo=timezone.utc)
    spaeter = frueh + timedelta(minutes=5)
    zeiten = [frueh, spaeter]
    monkeypatch.setattr(session, "jetzt", lambda: zeiten.pop(0))

    assert _start(tmp_path) == session.EXIT_OK
    erst = _lies(bundle)

    assert _start(tmp_path) == session.EXIT_OK
    zweit = _lies(bundle)

    assert zweit["gestartet"] == erst["gestartet"] == frueh.isoformat()
    assert zweit["heartbeat"] == spaeter.isoformat()
    assert zweit["heartbeat"] > erst["heartbeat"]
    for feld in ("id", "rolle", "verzeichnis", "pid", "prozess_start", "boot_id"):
        assert zweit[feld] == erst[feld]
    assert zweit["sperren"] == erst["sperren"]
    assert zweit["unter_agenten"] == erst["unter_agenten"]
    assert len(list((bundle / "sessions").glob("s*.json"))) == 1


# --- T6: kaputte Registry ---------------------------------------------------


def test_kaputte_registry_status(bundle, capsys):
    sessions = bundle / "sessions"
    sessions.mkdir()
    pfad = sessions / "sabc.json"
    pfad.write_text("{ kein json", encoding="utf-8")

    assert session.main(["status"]) == session.EXIT_OK

    ausgabe = capsys.readouterr().out
    assert "sabc.json" in ausgabe
    assert "fehlerhaft" in ausgabe
    # Keine Heilung, keine Sperrwirkung.
    assert pfad.read_text(encoding="utf-8") == "{ kein json"
    assert not list(bundle.rglob("*.lock"))


# --- T7: OKF-Scan-Isolation -------------------------------------------------


def _app_verzeichnis():
    for kandidat in Path(__file__).resolve().parents:
        for teil in (kandidat / "app", kandidat / "definitions" / "app"):
            if (teil / "okf_bundle.py").is_file():
                return teil
    raise AssertionError("app/okf_bundle.py nicht gefunden")


def test_scan_isolation(bundle, tmp_path, monkeypatch):
    (bundle / "index.md").write_text("# Index\n", encoding="utf-8")
    (bundle / "log.md").write_text("# Log\n", encoding="utf-8")
    (bundle / "aufgaben").mkdir()
    (bundle / "aufgaben" / "a1.md").write_text("# A1\n", encoding="utf-8")

    sys.path.insert(0, str(_app_verzeichnis()))
    import okf_bundle

    monkeypatch.setattr(okf_bundle, "BUNDLE_ROOT", str(bundle))
    vorher = okf_bundle.scan()

    assert _start(tmp_path) == session.EXIT_OK

    assert okf_bundle.scan() == vorher


# --- T8: gitignore ---------------------------------------------------------


def _gitignore_mit_session_mustern():
    """Projektwurzel, deren ``.gitignore`` die Session-Laufzeitmuster enthält."""
    for kandidat in Path(__file__).resolve().parents:
        gitignore = kandidat / ".gitignore"
        if gitignore.is_file() and "wissen/sessions/*.json" in gitignore.read_text(encoding="utf-8"):
            return kandidat
    return None


def _ignoriert(repo, pfad):
    ergebnis = subprocess.run(
        ["git", "-C", str(repo), "check-ignore", "-q", pfad],
        check=False,
        capture_output=True,
        text=True,
    )
    return ergebnis.returncode == 0


def test_gitignore_ignoriert_laufzeitdateien():
    repo = _gitignore_mit_session_mustern()
    if repo is None:
        # setup.sh verteilt die Session-Muster (noch) nicht in Zielprojekte;
        # geprüft wird die .gitignore des Quell-Repos.
        pytest.skip("Session-Muster nicht in dieser .gitignore")
    assert _ignoriert(repo, "wissen/sessions/sabc.json")
    assert not _ignoriert(repo, "wissen/sessions/log.md")
