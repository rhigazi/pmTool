"""Tests für den Tagesstart (A56): Log-Rotation, Session-Bereinigung,
Übersicht, Startprompts, App-URL und Detail-Links.

Alle Tests arbeiten auf ``tmp_path``-Bundles; das echte ``wissen/`` wird nie
beschrieben. Zeit, Probe und Boot-ID werden injiziert.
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
import session_abgleich  # noqa: E402
import tagesstart  # noqa: E402

JETZT = datetime(2026, 12, 13, 6, 0, 0, tzinfo=timezone.utc)
BOOT = "boot-test"
STARTZEIT = "4242.17"
PID = 4242


@pytest.fixture
def bundle(tmp_path, monkeypatch):
    """OKF-Bundle unter ``tmp_path/wissen`` als ``BUNDLE_ROOT``."""
    wurzel = tmp_path / "wissen"
    (wurzel / "sessions").mkdir(parents=True)
    (wurzel / "aufgaben").mkdir()
    (wurzel / "wellen").mkdir()
    (wurzel / "log.md").write_text(
        "# Projekt-Log\n\n- 2026-12-13T05:00:00+00:00 Start: Test\n", encoding="utf-8"
    )
    monkeypatch.setenv("BUNDLE_ROOT", str(wurzel))
    monkeypatch.setattr(session, "boot_id", lambda: BOOT)
    monkeypatch.setattr(session, "prozess_start", lambda pid: STARTZEIT)
    monkeypatch.setattr(session, "halter_pid", lambda parent_map=None: os.getpid())
    return wurzel


def _eintrag(bundle, session_id, **aenderungen):
    """Vollständiger Registry-Eintrag im Session-Format."""
    daten = {
        "id": session_id,
        "rolle": "coder",
        "name": f"Session {session_id}",
        "verzeichnis": ".",
        "pid": PID,
        "prozess_start": STARTZEIT,
        "boot_id": BOOT,
        "gestartet": JETZT.isoformat(),
        "heartbeat": JETZT.isoformat(),
        "unter_agenten": [],
        "sperren": [],
        "status": "aktiv",
        "markiert_loeschen": False,
    }
    daten.update(aenderungen)
    session.schreibe_registry(daten)
    return daten


def _probe(lebendige_pids):
    """Injizierte Probe: nur die genannten PIDs existieren (Identität passt)."""

    def probe(pid):
        lebt = pid in lebendige_pids
        return session_abgleich.Probe(
            pid_existiert=lebt,
            prozess_start=STARTZEIT if lebt else "",
            boot_id=BOOT if lebt else "",
        )

    return probe


def _ids(bundle):
    return {eintrag["id"] for eintrag in tagesstart.lade_registry_eintraege(bundle)}


# --- P1/T6: App-URL ----------------------------------------------------------


def test_t6_url_update_erhaelt_andere_schluessel(tmp_path):
    config = tmp_path / "config.json"
    config.write_text(
        json.dumps(
            {
                "bot_token": "123456:TEST",
                "chat_id": "42",
                "app_url": "https://alt.example",
                "fremd": {"verschachtelt": True},
            }
        ),
        encoding="utf-8",
    )

    daten = tagesstart.setze_app_url(config, " https://neu.example/ ")

    assert daten["app_url"] == "https://neu.example"
    gespeichert = json.loads(config.read_text(encoding="utf-8"))
    assert gespeichert["bot_token"] == "123456:TEST"
    assert gespeichert["chat_id"] == "42"
    assert gespeichert["fremd"] == {"verschachtelt": True}
    assert gespeichert["app_url"] == "https://neu.example"


def test_t6_url_update_legt_fehlende_datei_an(tmp_path):
    config = tmp_path / "neu" / "config.json"

    tagesstart.setze_app_url(config, "https://app.example")

    assert json.loads(config.read_text(encoding="utf-8")) == {
        "app_url": "https://app.example"
    }


def test_t6_leere_url_wird_abgelehnt(tmp_path):
    with pytest.raises(session.EingabeFehler):
        tagesstart.setze_app_url(tmp_path / "config.json", "   ")


def test_t6_kaputtes_json_wird_abgelehnt(tmp_path):
    config = tmp_path / "config.json"
    config.write_text("{kein json", encoding="utf-8")

    with pytest.raises(session.EingabeFehler):
        tagesstart.setze_app_url(config, "https://app.example")


def test_t6_cli_url_setzt_nur_app_url(tmp_path, capsys):
    config = tmp_path / "config.json"
    config.write_text(json.dumps({"bot_token": "1:T", "chat_id": "2"}), encoding="utf-8")

    code = tagesstart.main(["--config", str(config), "--url", "https://x.example/"])

    assert code == 0
    daten = json.loads(config.read_text(encoding="utf-8"))
    assert daten == {"bot_token": "1:T", "chat_id": "2", "app_url": "https://x.example"}
    assert "https://x.example" in capsys.readouterr().out


# --- P1/T7: Detail-Links -----------------------------------------------------


def test_t7_detail_link_mit_pfad_und_unicode():
    assert (
        tagesstart.detail_link("https://app.example/", "aufgaben/a56-tagesstart.md")
        == "https://app.example/#/detail/aufgaben%2Fa56-tagesstart.md"
    )
    assert (
        tagesstart.detail_link("https://app.example", "aufgaben/a b-ü.md")
        == "https://app.example/#/detail/aufgaben%2Fa%20b-%C3%BC.md"
    )


def test_t7_relativer_pfad(bundle):
    absolut = bundle / "aufgaben" / "a56-tagesstart.md"

    assert tagesstart.relativer_pfad(bundle, absolut) == "aufgaben/a56-tagesstart.md"
    assert (
        tagesstart.relativer_pfad(bundle, "aufgaben/a56-tagesstart.md")
        == "aufgaben/a56-tagesstart.md"
    )
    assert tagesstart.relativer_pfad(bundle, "/ganz/fremd.md") == "/ganz/fremd.md"


# --- P2/T1: Log-Rotation -----------------------------------------------------


def test_t1_log_rotation_archiviert_und_leert(bundle):
    log = bundle / "sessions" / "log.md"
    log.write_text("# Session-Log\n\n- alter Eintrag\n", encoding="utf-8")

    archiv = tagesstart.rotiere_log(log, bundle / "sessions" / "logs", JETZT)

    assert archiv == bundle / "sessions" / "logs" / "2026-12-13.md"
    assert log.read_text(encoding="utf-8") == ""
    assert "- alter Eintrag" in archiv.read_text(encoding="utf-8")


def test_t1_zweiter_start_haengt_an(bundle):
    log = bundle / "sessions" / "log.md"
    log.write_text("- erster\n", encoding="utf-8")
    tagesstart.rotiere_log(log, bundle / "sessions" / "logs", JETZT)
    log.write_text("- zweiter\n", encoding="utf-8")

    archiv = tagesstart.rotiere_log(log, bundle / "sessions" / "logs", JETZT)

    inhalt = archiv.read_text(encoding="utf-8")
    assert inhalt.count("- erster") == 1
    assert inhalt.count("- zweiter") == 1


def test_t1_leeres_log_rotiert_nicht(bundle):
    log = bundle / "sessions" / "log.md"
    log.write_text("", encoding="utf-8")

    assert tagesstart.rotiere_log(log, bundle / "sessions" / "logs", JETZT) is None
    assert not (bundle / "sessions" / "logs").exists()


def test_t1_getrennte_log_stroeme(bundle):
    pfad = bundle / "sessions" / "logs" / "2026-12-13-telegram.md"

    tagesstart.log_zeile(pfad, "Nachricht gesendet", JETZT)

    zeilen = pfad.read_text(encoding="utf-8").splitlines()
    assert len(zeilen) == 1
    assert zeilen[0].startswith("- 2026-12-13T06:00:00")
    assert zeilen[0].endswith("Nachricht gesendet")


# --- P3/T2+T3: Session-Bereinigung ------------------------------------------


def test_t2_tote_und_beendete_weg_lebende_markiert(bundle):
    _eintrag(bundle, "tot", pid=1111)
    _eintrag(bundle, "beendet", pid=2222, status="beendet")
    _eintrag(
        bundle,
        "idle",
        pid=3333,
        heartbeat=(JETZT - timedelta(hours=2)).isoformat(),
    )
    _eintrag(bundle, "aktiv", pid=4444, heartbeat=JETZT.isoformat())
    _eintrag(
        bundle,
        "arbeit",
        pid=5555,
        heartbeat=(JETZT - timedelta(hours=2)).isoformat(),
        sperren=["aufgabe:a50-sperr-durchsetzung"],
    )

    ergebnis = tagesstart.bereinige_sessions(
        bundle, jetzt=JETZT, probe=_probe({3333, 4444, 5555})
    )

    assert _ids(bundle) == {"idle", "aktiv", "arbeit"}
    assert ergebnis["entfernt"] == 2
    assert ergebnis["markiert"] == 1
    idle = session.lade_registry("idle")
    assert idle["status"] == session.STATUS_WARTET
    assert idle["wartet_seit"]
    assert session.lade_registry("aktiv")["status"] == "aktiv"
    assert session.lade_registry("arbeit")["status"] == "aktiv"


def test_t2_eigene_session_wird_nie_markiert_oder_entfernt(bundle):
    _eintrag(
        bundle,
        "eigene",
        pid=7777,
        heartbeat=(JETZT - timedelta(hours=5)).isoformat(),
    )

    tagesstart.bereinige_sessions(
        bundle, jetzt=JETZT, probe=_probe(set()), eigene_id="eigene"
    )

    assert _ids(bundle) == {"eigene"}
    assert session.lade_registry("eigene")["status"] == "aktiv"


def test_t3_andere_boot_id_gilt_als_tot(bundle):
    _eintrag(bundle, "alt", pid=6666, boot_id="boot-alt")

    tagesstart.bereinige_sessions(bundle, jetzt=JETZT, probe=_probe({6666}))

    assert "alt" not in _ids(bundle)


# --- P4/T4: Übersicht --------------------------------------------------------


def _aufgabe(bundle, name, titel, **felder):
    zeilen = ["---", "type: Task", f'title: "{titel}"']
    zeilen += [f"{schluessel}: {wert}" for schluessel, wert in felder.items()]
    zeilen += ["---", "", f"# {titel}", ""]
    pfad = bundle / "aufgaben" / name
    pfad.write_text("\n".join(zeilen), encoding="utf-8")
    return pfad


def test_t4_uebersicht_nennt_aktivitaet_arbeit_freigabe_und_postfach(bundle):
    _eintrag(
        bundle,
        "s1",
        name="A50 – Sperr-Durchsetzung",
        sperren=["aufgabe:a50-sperr-durchsetzung"],
    )
    inbox = bundle / "sessions" / "s1" / "inbox"
    inbox.mkdir(parents=True)
    (inbox / "nachricht.json").write_text("{}", encoding="utf-8")
    (bundle / "wellen" / "w3.md").write_text(
        "---\ntype: Welle\nfreigabe: true\n---\n", encoding="utf-8"
    )
    _aufgabe(
        bundle,
        "a99-test.md",
        "A99: Testaufgabe",
        task_status="offen",
        welle="wellen/w3.md",
    )

    text = tagesstart.erzeuge_uebersicht(bundle, jetzt=JETZT)

    assert "Letzte Aktivität" in text
    assert "A50 – Sperr-Durchsetzung" in text
    assert "a50-sperr-durchsetzung" in text
    assert "A99" in text
    assert "Freigabe" in text
    assert "s1" in text and "1" in text  # ungelesene Nachricht


def test_t4_uebersicht_ohne_daten(bundle):
    text = tagesstart.erzeuge_uebersicht(bundle, jetzt=JETZT)

    assert "Letzte Aktivität" in text


# --- P5/T5: Startprompts -----------------------------------------------------


def test_t5_startprompt_enthaelt_pflichten():
    prompt = tagesstart.startprompt(
        "A56 – Tagesstart", "a56-tagesstart", welle="wellen/w3.md"
    )

    assert "A56 – Tagesstart" in prompt
    assert "session.py start" in prompt
    assert "claim a56-tagesstart" in prompt
    assert "freigabe" in prompt.lower()
    assert "wellen/w3.md" in prompt
    assert "postfach lesen" in prompt
    assert "Master" in prompt


def test_t5_master_prompt():
    prompt = tagesstart.startprompt("Master – Session-Koordination")

    assert "Master – Session-Koordination" in prompt
    assert "session.py start" in prompt
    assert "tagesstart.py" in prompt


def test_t5_benoetigte_prompts_nur_freigegebene_offene_ohne_sperre(bundle):
    (bundle / "wellen" / "w3.md").write_text(
        "---\ntype: Welle\nfreigabe: true\n---\n", encoding="utf-8"
    )
    _aufgabe(
        bundle,
        "a99-frei.md",
        "A99: Freie Aufgabe",
        task_status="offen",
        freigabe="true",
        welle="wellen/w3.md",
    )
    _aufgabe(
        bundle,
        "a98-gesperrt.md",
        "A98: Gesperrte Aufgabe",
        task_status="offen",
        freigabe="true",
        welle="wellen/w3.md",
    )
    _eintrag(
        bundle,
        "s1",
        sperren=["aufgabe:a98-gesperrt"],
    )
    _aufgabe(
        bundle,
        "a97-fertig.md",
        "A97: Fertige Aufgabe",
        task_status="abgeschlossen",
        freigabe="true",
    )

    prompts = tagesstart.benoetigte_prompts(
        bundle, jetzt=JETZT, probe=_probe({PID})
    )
    namen = [eintrag["name"] for eintrag in prompts]

    assert "Master – Session-Koordination" in namen
    assert any(name.startswith("A99 –") for name in namen)
    assert not any(name.startswith("A98 –") for name in namen)
    assert not any(name.startswith("A97 –") for name in namen)


def test_t5_name_schema():
    assert (
        tagesstart.session_name("A56: Tagesstart, Session-Bereinigung und mehr")
        == "A56 – Tagesstart"
    )
    assert tagesstart.session_name("Ohne Kennung") == "Ohne Kennung"


def test_einstieg_help_ohne_nameerror():
    """Regression: der Einstieg ``sys.exit(main())`` braucht ``import sys``.

    Ein reiner Import-Test deckt das nicht ab, weil der Fehler erst unter
    ``__main__`` auftritt; deshalb wird das Skript als Subprocess gestartet.
    """
    skript = Path(__file__).resolve().parents[1] / "tagesstart.py"
    lauf = subprocess.run(
        [sys.executable, str(skript), "--help"],
        capture_output=True,
        text=True,
        timeout=60,
    )

    assert lauf.returncode == 0, lauf.stderr
    assert "usage:" in lauf.stdout
