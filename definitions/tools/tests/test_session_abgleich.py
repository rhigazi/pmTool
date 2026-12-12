"""Tests für die reine Lebendigkeitsprüfung ``session_abgleich.ist_lebendig`` (A46-P1).

Die Umgebungsprobe wird injiziert (``PID existiert``, ``Prozess-Startzeit``,
``Boot-ID``); die Tests brauchen weder echte Prozesse noch Dateizugriffe.
``pid``/``prozess_start``/``boot_id`` folgen dem Registry-Format aus A45
(``session.py``). ``jetzt`` wird ebenfalls injiziert.
"""

import builtins
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import session_abgleich  # noqa: E402

JETZT = datetime(2026, 12, 12, 12, 0, 0, tzinfo=timezone.utc)
PID = 4242
STARTZEIT = "4242.17"
BOOT = "boot-test"


def _eintrag(**aenderungen):
    """Registry-Eintrag im A45-Format, standardmäßig mit lebendiger Identität."""
    daten = {
        "id": "abc",
        "pid": PID,
        "prozess_start": STARTZEIT,
        "boot_id": BOOT,
        "heartbeat": JETZT.isoformat(),
    }
    daten.update(aenderungen)
    return daten


def _probe(pid_existiert=True, prozess_start=STARTZEIT, boot_id=BOOT):
    """Injizierte Probe; liefert das Ergebnis der Umgebungsabfrage für einen PID."""
    aufrufe = []

    def probe(pid):
        aufrufe.append(pid)
        return session_abgleich.Probe(
            pid_existiert=pid_existiert,
            prozess_start=prozess_start,
            boot_id=boot_id,
        )

    probe.aufrufe = aufrufe
    return probe


# --- T1: alter Heartbeat, Prozess lebt --------------------------------------


def test_alter_heartbeat_ist_lebendig():
    eintrag = _eintrag(heartbeat=(JETZT - timedelta(hours=2)).isoformat())
    probe = _probe()

    assert session_abgleich.ist_lebendig(eintrag, probe, JETZT) is True
    # Die Probe wird mit dem gespeicherten PID befragt.
    assert probe.aufrufe == [PID]


# --- T2: PID fehlt ----------------------------------------------------------


def test_fehlender_pid_ist_tot():
    assert session_abgleich.ist_lebendig(_eintrag(), _probe(pid_existiert=False), JETZT) is False


# --- T3: Startzeit weicht ab (PID-Wiederverwendung) -------------------------


def test_abweichende_startzeit_ist_tot():
    assert session_abgleich.ist_lebendig(_eintrag(), _probe(prozess_start="9999.99"), JETZT) is False


# --- T4: Boot-ID weicht ab (Container-Neustart) ----------------------------


def test_abweichende_boot_id_ist_tot():
    assert session_abgleich.ist_lebendig(_eintrag(), _probe(boot_id="boot-neu"), JETZT) is False


# --- T5: frischer Heartbeat täuscht nicht ----------------------------------


def test_frischer_heartbeat_taeuscht_nicht():
    eintrag = _eintrag(heartbeat=JETZT.isoformat())

    assert session_abgleich.ist_lebendig(eintrag, _probe(pid_existiert=False), JETZT) is False


# --- T6: Reinheit (kein Prozess-, Datei- oder Uhrzugriff) ------------------


def _verboten(name):
    def verboten(*args, **kwargs):
        raise AssertionError(f"ist_lebendig darf {name} nicht aufrufen")

    return verboten


class _VerboteneZeit:
    """Ersatz für ``datetime``: Systemzeit lesen ist in der reinen Funktion verboten."""

    @classmethod
    def now(cls, *args, **kwargs):
        raise AssertionError("ist_lebendig darf die Systemzeit nicht lesen")


def test_ist_rein_ohne_prozess_datei_und_uhrzugriff(monkeypatch):
    monkeypatch.setattr(os, "kill", _verboten("os.kill"))
    monkeypatch.setattr(os, "stat", _verboten("os.stat"))
    monkeypatch.setattr(builtins, "open", _verboten("open"))
    monkeypatch.setattr(Path, "open", _verboten("Path.open"))
    monkeypatch.setattr(Path, "read_text", _verboten("Path.read_text"))
    monkeypatch.setattr(session_abgleich, "datetime", _VerboteneZeit)

    assert session_abgleich.ist_lebendig(_eintrag(), _probe(), JETZT) is True
    assert session_abgleich.ist_lebendig(_eintrag(), _probe(pid_existiert=False), JETZT) is False
