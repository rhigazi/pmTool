#!/usr/bin/env python3
"""Session-Registry und gemeinsame Helfer für parallele Arbeitssessions.

Jede Arbeitssession (Top-Level-Prozess) hat genau einen Eintrag
``wissen/sessions/s<id>.json``. Unter-Agenten sind Kinder dieses Eintrags und
bekommen keine eigene Datei. Laufzeitdateien sind JSON (kein OKF-Scan); die
Historie steht im getrackten ``wissen/sessions/log.md``.

Aufruf:
    python3 session.py start [--session ID] [--rolle PM] [--verzeichnis DIR]
    python3 session.py heartbeat [--session ID]
    python3 session.py ende [--session ID]
    python3 session.py status [--session ID]
    python3 session.py nachricht senden --an ID --text TEXT [--betreff TEXT]
    python3 session.py postfach lesen [--session ID]
    python3 session.py postfach quittieren DATEI
    python3 session.py uebergabe schreiben AUFGABE --stand ... --naechster-schritt ...
        --offene-fragen ... --belege ...

Nachrichten liegen als JSON im Postfach des Empfängers
(``wissen/sessions/<id>/inbox/`` bzw. ``gelesen/``) und berühren den OKF-Scan
nicht.

Identität: ``OPENCODE_SESSION_ID`` (Override ``--session``), Rolle ``--rolle``
(Default ``PM``), Arbeitsverzeichnis ``--verzeichnis`` (Default CWD).

Exit-Codes: 0 ok, 2 Eingabe/ID/Zustellbarkeit, 3 Aufgabe belegt,
4 Dateikonflikt, 5 fremde Sperre, 1 unerwarteter Fehler (Meldung auf stderr).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

EXIT_OK = 0
EXIT_FEHLER = 1
EXIT_EINGABE = 2
EXIT_BELEGT = 3
EXIT_KONFLIKT = 4
EXIT_FREMDE_SPERRE = 5

# Zwölf Felder je Registry-Eintrag (Reihenfolge = Dokumentation, JSON sortiert).
REGISTRY_FELDER = (
    "id",
    "rolle",
    "verzeichnis",
    "pid",
    "prozess_start",
    "boot_id",
    "gestartet",
    "heartbeat",
    "unter_agenten",
    "sperren",
    "status",
    "markiert_loeschen",
)

STANDARD_ROLLE = "PM"
STATUS_AKTIV = "aktiv"
STATUS_BEENDET = "beendet"

SESSIONS_UNTERVERZEICHNIS = "sessions"
SPERREN_UNTERVERZEICHNIS = "sperren"
LOG_DATEINAME = "log.md"
REGISTRY_ENDUNG = ".json"

# Postfach (A48): je Session ``inbox/`` und ``gelesen/``, Archiv beim Aufräumen.
POSTFACH_INBOX = "inbox"
POSTFACH_GELESEN = "gelesen"
POSTFACH_ARCHIV = "archiv"
NACHRICHT_ENDUNG = ".json"
NACHRICHT_FELDER = ("von", "an", "zeit", "text", "betreff")

# Übergabe-Abschnitt in Aufgaben-Dateien (A48).
UEBERGABE_UEBERSCHRIFT = "# Übergabe"
UEBERGABE_FELDER = ("Stand", "Nächster Schritt", "Offene Fragen", "Belege")


class SessionFehler(Exception):
    """Basisfehler des Werkzeugs; die Meldung ist für die CLI-Ausgabe gedacht."""

    exit_code = EXIT_FEHLER


class EingabeFehler(SessionFehler):
    """Fehlende oder unzulässige Eingabe (Session-ID, Eintrag)."""

    exit_code = EXIT_EINGABE


# --- Gemeinsame Helfer (stabile Schnittstelle für A46–A48) ------------------


def bundle_root() -> Path:
    """OKF-Bundle-Wurzel: ``BUNDLE_ROOT`` oder Aufwärtssuche nach ``wissen/``.

    Ohne ``wissen/`` endet der Aufruf mit ``EingabeFehler`` statt still in ein
    fremdes Verzeichnis zu schreiben.
    """
    wert = os.environ.get("BUNDLE_ROOT")
    if wert:
        return Path(wert)
    hier = Path.cwd()
    for kandidat in (hier, *hier.parents):
        if (kandidat / "wissen").is_dir():
            return kandidat / "wissen"
    raise EingabeFehler("OKF-Bundle nicht gefunden (kein wissen/ im CWD oder darüber).")


def sessions_verzeichnis() -> Path:
    """Verzeichnis der Registry-Dateien (``wissen/sessions``)."""
    return bundle_root() / SESSIONS_UNTERVERZEICHNIS


def sperren_verzeichnis() -> Path:
    """Ablage für Sperrdateien der Sessions (von A47 verfeinert)."""
    return sessions_verzeichnis() / SPERREN_UNTERVERZEICHNIS


def registry_pfad(session_id: str) -> Path:
    """Registry-Datei einer Session: ``wissen/sessions/s<id>.json``."""
    return sessions_verzeichnis() / f"s{session_id}{REGISTRY_ENDUNG}"


def normalisiere_pfad(pfad) -> str:
    """Vereinheitlicht ``./``-relative und absolute Pfade als Bundle-relative.

    Pfade unterhalb der Bundle-Wurzel werden relativ (POSIX) zurückgegeben,
    alles andere bleibt als realer absoluter Pfad erhalten.
    """
    if pfad is None:
        return ""
    wurzel = Path(os.path.realpath(bundle_root()))
    kandidat = Path(str(pfad))
    if not kandidat.is_absolute():
        kandidat = wurzel / kandidat
    echt = Path(os.path.realpath(kandidat))
    try:
        return echt.relative_to(wurzel).as_posix()
    except ValueError:
        return echt.as_posix()


def jetzt() -> datetime:
    """Aktuelle UTC-Zeit; in Tests injizierbar."""
    return datetime.now(timezone.utc)


def _zeitstempel(zeit: datetime) -> str:
    if zeit.tzinfo is None:
        zeit = zeit.replace(tzinfo=timezone.utc)
    return zeit.astimezone(timezone.utc).isoformat()


def _dateistempel(zeit: datetime) -> str:
    """Dateisystem-sicherer UTC-Zeitstempel (Mikrosekunden, sortierbar)."""
    if zeit.tzinfo is None:
        zeit = zeit.replace(tzinfo=timezone.utc)
    return zeit.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")


def prozess_start(pid: int) -> str:
    """Startzeit des Prozesses aus ``/proc/<pid>/stat`` (Feld 22, Ticks)."""
    try:
        inhalt = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8")
    except OSError:
        return ""
    felder = inhalt.rsplit(")", 1)[-1].split()
    # Nach dem Kommando beginnt Feld 3 (state); starttime ist Feld 22 → Index 19.
    return felder[19] if len(felder) > 19 else ""


def boot_id() -> str:
    """Boot-ID des Containers/Rechners (erkennt Neustarts)."""
    try:
        return Path("/proc/sys/kernel/random/boot_id").read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def _lese_registry_datei(pfad: Path) -> tuple[dict | None, str | None]:
    """Tolerant lesen: ``(eintrag, fehler)``; fehlende Datei = ``(None, None)``."""
    try:
        roh = pfad.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None, None
    except UnicodeDecodeError:
        return None, "nicht UTF-8"
    except OSError:
        return None, "Datei nicht lesbar"
    try:
        daten = json.loads(roh)
    except json.JSONDecodeError:
        return None, "ungültiges JSON"
    if not isinstance(daten, dict):
        return None, "kein JSON-Objekt"
    return daten, None


def lade_registry(session_id: str) -> dict:
    """Registry einer Session tolerant lesen; fehlt/kaputt → ``{}``."""
    eintrag, _fehler = _lese_registry_datei(registry_pfad(session_id))
    return eintrag or {}


def _schreibe_atomar(ziel: Path, inhalt: str) -> None:
    """Schreibt Text atomar (Temp-Datei + ``os.replace``) — nie halbe Dateien.

    Der Dateimodus eines bestehenden Ziels bleibt erhalten (sonst 0644), weil
    ``mkstemp`` sonst still 0600 setzen würde.
    """
    ziel.parent.mkdir(parents=True, exist_ok=True)
    modus = stat.S_IMODE(ziel.stat().st_mode) if ziel.exists() else 0o644

    fd, temp = tempfile.mkstemp(dir=ziel.parent, prefix=".tmp-", suffix=ziel.suffix)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as datei:
            datei.write(inhalt)
            datei.flush()
            os.fsync(datei.fileno())
        os.chmod(temp, modus)
        os.replace(temp, ziel)
    except BaseException:
        Path(temp).unlink(missing_ok=True)
        raise


def schreibe_registry(eintrag: dict) -> Path:
    """Schreibt einen Registry-Eintrag atomar (Temp-Datei + ``os.replace``)."""
    session_id = str(eintrag.get("id") or "").strip()
    if not session_id:
        raise EingabeFehler("Eintrag ohne id")

    ziel = registry_pfad(session_id)
    inhalt = json.dumps(eintrag, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    _schreibe_atomar(ziel, inhalt)
    return ziel


def log_zeile(text: str, zeit: datetime | None = None) -> Path:
    """Hängt eine Zeile append-only an ``wissen/sessions/log.md`` an."""
    pfad = sessions_verzeichnis() / LOG_DATEINAME
    pfad.parent.mkdir(parents=True, exist_ok=True)
    zeile = f"- {_zeitstempel(zeit or jetzt())} {text}\n"
    with pfad.open("a", encoding="utf-8") as datei:
        datei.write(zeile)
    return pfad


# --- Identität -------------------------------------------------------------


def ermittle_session_id(cli_wert: str | None) -> str | None:
    """Session-ID aus ``--session`` (Vorrang) oder ``OPENCODE_SESSION_ID``."""
    kandidat = cli_wert if cli_wert is not None else os.environ.get("OPENCODE_SESSION_ID")
    if kandidat is None:
        return None
    kandidat = kandidat.strip()
    return kandidat or None


def _pruefe_session_id(session_id: str | None) -> str:
    if not session_id:
        raise EingabeFehler("Session-ID fehlt (OPENCODE_SESSION_ID oder --session).")
    if session_id in (".", "..") or any(zeichen in session_id for zeichen in ("/", "\\", "\x00")):
        raise EingabeFehler(f"Session-ID ist unzulässig: {session_id!r}")
    return session_id


# --- Befehle ---------------------------------------------------------------


def _standard_eintrag(
    session_id: str, rolle: str, verzeichnis: str, zeit: datetime
) -> dict:
    """Vollständiger Registry-Eintrag mit allen zwölf Feldern."""
    return {
        "id": session_id,
        "rolle": rolle,
        "verzeichnis": normalisiere_pfad(verzeichnis),
        "pid": os.getpid(),
        "prozess_start": prozess_start(os.getpid()),
        "boot_id": boot_id(),
        "gestartet": _zeitstempel(zeit),
        "heartbeat": _zeitstempel(zeit),
        "unter_agenten": [],
        "sperren": [],
        "status": STATUS_AKTIV,
        "markiert_loeschen": False,
    }


def cmd_start(args) -> int:
    """Registriert die Session bzw. frischt sie idempotent auf.

    Bei einer Wiederholung bleiben ``gestartet`` und alle bestehenden Werte
    erhalten; fehlende der zwölf Felder werden aus dem Standard-Eintrag
    ergänzt. ``--rolle`` und ``--verzeichnis`` werden dann absichtlich
    ignoriert, damit ein erneuter ``start`` die laufende Session nicht
    umschreibt. Die ``id`` stammt immer aus der Session-ID, nie aus der Datei.
    """
    session_id = _pruefe_session_id(ermittle_session_id(args.session))
    rolle = (args.rolle or STANDARD_ROLLE).strip() or STANDARD_ROLLE
    verzeichnis = args.verzeichnis or os.getcwd()
    zeit = jetzt()

    bestand = lade_registry(session_id)
    standard = _standard_eintrag(session_id, rolle, verzeichnis, zeit)
    if bestand:
        eintrag = {**standard, **bestand, "id": session_id}
        neu = False
    else:
        eintrag = standard
        neu = True
    # Idempotent: nur Heartbeat/Status auffrischen, alles andere bleibt.
    eintrag["heartbeat"] = _zeitstempel(zeit)
    eintrag["status"] = STATUS_AKTIV

    schreibe_registry(eintrag)
    if neu:
        log_zeile(f"Start: s{session_id} ({eintrag['rolle']})", zeit=zeit)
    print(f"Session s{session_id} bereit ({eintrag['rolle']}, {eintrag['status']}).")
    return EXIT_OK


def _lade_registrierten_eintrag(session_id: str | None) -> tuple[str, dict]:
    """Prüft die Session-ID und liefert ``(id, eintrag)`` eines Eintrags.

    Fehlt die Session oder ist sie nicht registriert, endet der Befehl mit
    Exit 2; es wird keine Datei angelegt.
    """
    geprueft = _pruefe_session_id(session_id)
    eintrag = lade_registry(geprueft)
    if not eintrag or eintrag.get("id") != geprueft:
        raise EingabeFehler(f"Session s{geprueft} ist nicht registriert.")
    return geprueft, eintrag


def cmd_heartbeat(args) -> int:
    """Frischt ausschließlich ``heartbeat`` und ``status`` auf; kein Log."""
    session_id, eintrag = _lade_registrierten_eintrag(ermittle_session_id(args.session))
    zeit = jetzt()

    eintrag = dict(eintrag)
    eintrag["heartbeat"] = _zeitstempel(zeit)
    eintrag["status"] = STATUS_AKTIV
    schreibe_registry(eintrag)

    print(f"Session s{session_id} aktiv (Heartbeat {eintrag['heartbeat']}).")
    return EXIT_OK


def cmd_ende(args) -> int:
    """Setzt ``status: beendet`` und loggt einmalig; zweiter Aufruf ist still."""
    session_id, eintrag = _lade_registrierten_eintrag(ermittle_session_id(args.session))
    zeit = jetzt()

    if eintrag.get("status") != STATUS_BEENDET:
        eintrag = dict(eintrag)
        eintrag["status"] = STATUS_BEENDET
        schreibe_registry(eintrag)
        log_zeile(f"Ende: s{session_id} ({eintrag.get('rolle', '?')})", zeit=zeit)

    print(f"Session s{session_id} {eintrag.get('status', STATUS_BEENDET)}.")
    return EXIT_OK


def cmd_status(args) -> int:
    verzeichnis = sessions_verzeichnis()
    if args.session:
        session_id = _pruefe_session_id(args.session)
        dateien = [registry_pfad(session_id)]
    elif verzeichnis.is_dir():
        dateien = sorted(verzeichnis.glob(f"*{REGISTRY_ENDUNG}"))
    else:
        dateien = []

    if not dateien:
        print("Keine Sessions registriert.")
        return EXIT_OK

    for pfad in dateien:
        try:
            eintrag, fehler = _lese_registry_datei(pfad)
        except Exception:  # letzte Verteidigung: eine Datei darf die Liste nie kippen
            print(f"{pfad.name}: fehlerhaft (nicht lesbar)")
            continue
        if fehler is not None:
            print(f"{pfad.name}: fehlerhaft ({fehler})")
            continue
        if eintrag is None:
            print(f"{pfad.name}: nicht registriert")
            continue
        print(
            "s{id}: {status} · Rolle {rolle} · Verzeichnis {verzeichnis} · Heartbeat {heartbeat}".format(
                id=eintrag.get("id", "?"),
                status=eintrag.get("status", "?"),
                rolle=eintrag.get("rolle", "?"),
                verzeichnis=eintrag.get("verzeichnis", "?"),
                heartbeat=eintrag.get("heartbeat", "?"),
            )
        )
    return EXIT_OK


# --- Postfach und Übergabe (A48) -------------------------------------------


def postfach_verzeichnis(session_id: str, art: str = POSTFACH_INBOX) -> Path:
    """Ablage einer Session: ``wissen/sessions/<id>/<art>`` (inbox/gelesen)."""
    return sessions_verzeichnis() / session_id / art


def _pruefe_nachricht_datei(name: str) -> str:
    """Nur ein reiner JSON-Dateiname ist zulässig (kein Pfadausbruch)."""
    text = str(name or "")
    if (
        not text
        or text in (".", "..")
        or any(zeichen in text for zeichen in ("/", "\\", "\x00"))
        or not text.endswith(NACHRICHT_ENDUNG)
    ):
        raise EingabeFehler(f"Nachrichtendatei ist unzulässig: {name!r}")
    return text


def sende_nachricht(
    an: str, von: str, text: str, betreff: str = "", zeit: datetime | None = None
) -> Path:
    """Legt eine Nachricht atomar und eindeutig im Postfach von ``an`` ab.

    Der Empfänger muss registriert sein (:class:`EingabeFehler` sonst). Die
    Datei entsteht per ``O_EXCL``; existiert der Name schon (gleiche
    Mikrosekunde, gleicher Absender), wird ein Zähler angehängt. Eine
    bestehende Nachricht wird nie überschrieben.
    """
    _pruefe_session_id(an)
    _pruefe_session_id(von)
    _lade_registrierten_eintrag(an)
    if not str(text or "").strip():
        raise EingabeFehler("Nachrichtentext fehlt.")

    zeit = zeit or jetzt()
    ziel = postfach_verzeichnis(an, POSTFACH_INBOX)
    ziel.mkdir(parents=True, exist_ok=True)
    nachricht = {
        "von": von,
        "an": an,
        "zeit": _zeitstempel(zeit),
        "text": text,
        "betreff": betreff or "",
    }
    inhalt = json.dumps(nachricht, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    basis = f"{_dateistempel(zeit)}-{von}"

    nummer = 0
    while True:
        if nummer == 0:
            name = f"{basis}{NACHRICHT_ENDUNG}"
        else:
            name = f"{basis}-{nummer}{NACHRICHT_ENDUNG}"
        pfad = ziel / name
        try:
            fd = os.open(pfad, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        except FileExistsError:
            nummer += 1
            continue
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as datei:
                datei.write(inhalt)
                datei.flush()
                os.fsync(datei.fileno())
        except BaseException:
            pfad.unlink(missing_ok=True)
            raise
        return pfad


def _lese_nachricht(pfad: Path) -> dict | None:
    """Tolerant eine Nachricht lesen; fehlt/kaputt → ``None``."""
    try:
        daten = json.loads(pfad.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    return daten if isinstance(daten, dict) else None


def lade_nachrichten(session_id: str) -> list[tuple[Path, dict | None]]:
    """Ungelesene Nachrichten chronologisch; unlesbare Dateien mit ``None``.

    Sortiert nach dem Feld ``zeit`` (Fallback Dateiname), damit die Reihenfolge
    nicht von der Verzeichnis-Reihenfolge abhängt.
    """
    _pruefe_session_id(session_id)
    verzeichnis = postfach_verzeichnis(session_id, POSTFACH_INBOX)
    if not verzeichnis.is_dir():
        return []

    nachrichten = [
        (pfad, _lese_nachricht(pfad))
        for pfad in verzeichnis.glob(f"*{NACHRICHT_ENDUNG}")
        if pfad.is_file()
    ]
    nachrichten.sort(
        key=lambda eintrag: (
            1 if eintrag[1] is None else 0,
            str((eintrag[1] or {}).get("zeit") or ""),
            eintrag[0].name,
        )
    )
    return nachrichten


def _freier_dateiname(verzeichnis: Path, name: str) -> Path:
    """Erster freier Name; bei Kollision Zähler vor der Endung (nie überschreiben)."""
    basis = name[: -len(NACHRICHT_ENDUNG)]
    ziel = verzeichnis / name
    nummer = 1
    while ziel.exists():
        ziel = verzeichnis / f"{basis}-{nummer}{NACHRICHT_ENDUNG}"
        nummer += 1
    return ziel


def quittiere_nachricht(session_id: str, dateiname: str) -> Path | None:
    """Verschiebt eine Nachricht nach ``gelesen/``; idempotent.

    Existiert in ``gelesen/`` schon eine Datei gleichen Namens, wird ein
    eindeutiger Zählername vergeben – keine Nachricht wird überschrieben oder
    gelöscht. Liefert das Ziel oder ``None``, wenn die Nachricht bereits
    quittiert war (auch bei parallelen Aufrufen). Ein unbekannter Dateiname ist
    ein Eingabefehler (Exit 2).
    """
    _pruefe_session_id(session_id)
    name = _pruefe_nachricht_datei(dateiname)
    gelesen = postfach_verzeichnis(session_id, POSTFACH_GELESEN)
    quelle = postfach_verzeichnis(session_id, POSTFACH_INBOX) / name

    if not quelle.is_file():
        if (gelesen / name).is_file():
            return None
        raise EingabeFehler(f"Nachricht nicht gefunden: {name}")

    gelesen.mkdir(parents=True, exist_ok=True)
    ziel = _freier_dateiname(gelesen, name)
    try:
        os.replace(quelle, ziel)
    except FileNotFoundError:
        # Parallel quittiert: die Quelle ist inzwischen weg → harmlos.
        return None
    return ziel


def aufgaben_verzeichnis() -> Path:
    """Verzeichnis der Aufgaben-Dateien (``wissen/aufgaben``)."""
    return bundle_root() / "aufgaben"


def finde_aufgabe(aufgabe: str) -> Path:
    """Aufgaben-Datei zu Pfad oder Kennung (``A48``/``a48``/``a34.001``).

    Ein Pfad ist nur zulässig, wenn er eine ``.md``-Datei unter
    ``wissen/aufgaben/`` ist; alles andere endet mit Exit 2.
    """
    text = str(aufgabe or "").strip()
    if not text:
        raise EingabeFehler("Aufgabe fehlt.")

    pfad = Path(text)
    if pfad.is_file():
        echt = Path(os.path.realpath(pfad))
        if echt.suffix.lower() != ".md":
            raise EingabeFehler(f"Aufgabe muss eine .md-Datei sein: {text}")
        wurzel = Path(os.path.realpath(aufgaben_verzeichnis()))
        if not echt.is_relative_to(wurzel):
            raise EingabeFehler(f"Aufgabe liegt außerhalb von wissen/aufgaben/: {text}")
        return pfad

    kennung = text.lower()
    if kennung.startswith("a"):
        kennung = kennung[1:]
    if not re.fullmatch(r"[0-9]+(\.[0-9]{3})?", kennung):
        raise EingabeFehler(f"Aufgabe nicht gefunden: {text}")

    wurzel = aufgaben_verzeichnis()
    treffer = sorted(wurzel.glob(f"a{kennung}-*.md")) or sorted(wurzel.glob(f"a{kennung}.md"))
    if not treffer:
        raise EingabeFehler(f"Aufgabe nicht gefunden: {text}")
    if len(treffer) > 1:
        raise EingabeFehler(f"Aufgabe ist mehrdeutig: {text}")
    return treffer[0]


def _uebergabe_felder(stand, naechster_schritt, offene_fragen, belege) -> dict:
    """Pflichtfelder prüfen; fehlt eines, bleibt die Datei unverändert (Exit 2)."""
    felder = {
        "Stand": str(stand or "").strip(),
        "Nächster Schritt": str(naechster_schritt or "").strip(),
        "Offene Fragen": str(offene_fragen or "").strip(),
        "Belege": str(belege or "").strip(),
    }
    fehlend = [name for name, wert in felder.items() if not wert]
    if fehlend:
        raise EingabeFehler(
            "Übergabe unvollständig; Pflichtfelder fehlen: " + ", ".join(fehlend)
        )
    return felder


def _uebergabe_abschnitt(felder: dict) -> str:
    """Markdown-Abschnitt ``# Übergabe`` mit den vier Pflichtfeldern."""
    teile = [UEBERGABE_UEBERSCHRIFT, ""]
    for name in UEBERGABE_FELDER:
        teile.extend([f"## {name}", felder[name], ""])
    return "\n".join(teile).rstrip("\n") + "\n"


_UEBERGABE_KOPF = re.compile(r"^# Übergabe\s*$", re.MULTILINE)
_TOP_UEBERSCHRIFT = re.compile(r"^# ", re.MULTILINE)


def aktualisiere_uebergabe(text: str, abschnitt: str) -> str:
    """Ersetzt den ``# Übergabe``-Abschnitt oder hängt ihn an (nie doppelt)."""
    treffer = _UEBERGABE_KOPF.search(text)
    if treffer is None:
        basis = text if not text or text.endswith("\n") else text + "\n"
        return basis + ("\n" if basis else "") + abschnitt

    naechste = _TOP_UEBERSCHRIFT.search(text, treffer.end())
    ende = naechste.start() if naechste else len(text)
    rueckstand = text[ende:]
    return text[: treffer.start()] + abschnitt + ("\n" if rueckstand else "") + rueckstand


def schreibe_uebergabe(pfad: Path, felder: dict) -> Path:
    """Aktualisiert den Übergabe-Abschnitt einer Aufgaben-Datei atomar."""
    text = pfad.read_text(encoding="utf-8")
    _schreibe_atomar(pfad, aktualisiere_uebergabe(text, _uebergabe_abschnitt(felder)))
    return pfad


def raeume_postfach_auf(session_id: str, zeit: datetime | None = None) -> Path | None:
    """Archiviert das Postfach einer entfernten Session (keine Waisen).

    Vorbereiteter Hook für das Aufräumen: A46/A50 hängen ihn ein, wenn eine
    Session entfernt wird (nach dem Löschen der Registry-Datei).
    ``wissen/sessions/<id>/`` wandert dann nach
    ``wissen/sessions/archiv/<id>-<zeitstempel>/``. Fehlt das Postfach, ist der
    Aufruf ein No-op (idempotent).
    """
    _pruefe_session_id(session_id)
    postfach = sessions_verzeichnis() / session_id
    if not postfach.is_dir():
        return None

    zeit = zeit or jetzt()
    archiv = sessions_verzeichnis() / POSTFACH_ARCHIV
    archiv.mkdir(parents=True, exist_ok=True)
    stempel = _dateistempel(zeit)
    ziel = archiv / f"{session_id}-{stempel}"
    nummer = 1
    while ziel.exists():
        ziel = archiv / f"{session_id}-{stempel}-{nummer}"
        nummer += 1

    os.replace(postfach, ziel)
    log_zeile(f"Postfach archiviert: {session_id} -> {ziel.name}", zeit=zeit)
    return ziel


def cmd_nachricht_senden(args) -> int:
    von = _pruefe_session_id(ermittle_session_id(args.session))
    an = _pruefe_session_id(args.an)
    pfad = sende_nachricht(an=an, von=von, text=args.text, betreff=args.betreff or "")
    print(f"Nachricht an s{an} zugestellt: {pfad.name}")
    return EXIT_OK


def cmd_postfach_lesen(args) -> int:
    session_id = _pruefe_session_id(ermittle_session_id(args.session))
    nachrichten = lade_nachrichten(session_id)
    if not nachrichten:
        print("Keine ungelesenen Nachrichten.")
        return EXIT_OK

    for pfad, daten in nachrichten:
        if daten is None:
            print(f"Warnung: {pfad.name} ist unlesbar.")
            continue
        betreff = daten.get("betreff") or "(ohne Betreff)"
        print(
            f"{pfad.name} · {daten.get('zeit', '?')} · von {daten.get('von', '?')} · {betreff}"
        )
        for zeile in str(daten.get("text") or "").splitlines():
            print(f"  {zeile}")
    return EXIT_OK


def cmd_postfach_quittieren(args) -> int:
    session_id = _pruefe_session_id(ermittle_session_id(args.session))
    ziel = quittiere_nachricht(session_id, args.datei)
    if ziel is None:
        print(f"Nachricht {args.datei} ist bereits quittiert.")
    else:
        print(f"Nachricht {args.datei} quittiert.")
    return EXIT_OK


def cmd_uebergabe_schreiben(args) -> int:
    felder = _uebergabe_felder(
        args.stand, args.naechster_schritt, args.offene_fragen, args.belege
    )
    pfad = finde_aufgabe(args.aufgabe)
    schreibe_uebergabe(pfad, felder)
    print(f"Übergabe in {normalisiere_pfad(pfad)} aktualisiert.")
    return EXIT_OK


# --- CLI -------------------------------------------------------------------


def erstelle_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="session.py",
        description="Session-Registry parallel laufender Arbeitssessions.",
    )
    befehle = parser.add_subparsers(dest="befehl", required=True)

    p_start = befehle.add_parser("start", help="Session registrieren bzw. auffrischen")
    p_start.add_argument("--session", help="Session-ID (Default: OPENCODE_SESSION_ID)")
    p_start.add_argument("--rolle", default=STANDARD_ROLLE, help="Rolle (Default: PM)")
    p_start.add_argument("--verzeichnis", help="Arbeitsverzeichnis (Default: CWD)")
    p_start.set_defaults(func=cmd_start)

    p_heartbeat = befehle.add_parser("heartbeat", help="Heartbeat und Status auffrischen")
    p_heartbeat.add_argument("--session", help="Session-ID (Default: OPENCODE_SESSION_ID)")
    p_heartbeat.set_defaults(func=cmd_heartbeat)

    p_ende = befehle.add_parser("ende", help="Session beenden und loggen")
    p_ende.add_argument("--session", help="Session-ID (Default: OPENCODE_SESSION_ID)")
    p_ende.set_defaults(func=cmd_ende)

    p_status = befehle.add_parser("status", help="Registry-Status anzeigen")
    p_status.add_argument("--session", help="Nur diese Session anzeigen")
    p_status.set_defaults(func=cmd_status)

    p_nachricht = befehle.add_parser("nachricht", help="Nachrichten zwischen Sessions")
    nachricht_befehle = p_nachricht.add_subparsers(dest="nachricht_befehl", required=True)
    p_senden = nachricht_befehle.add_parser("senden", help="Nachricht an eine Session senden")
    p_senden.add_argument("--an", required=True, help="Empfänger-Session-ID")
    p_senden.add_argument("--text", required=True, help="Nachrichtentext")
    p_senden.add_argument("--betreff", default="", help="Betreff (optional)")
    p_senden.add_argument(
        "--session", help="Absender-Session-ID (Default: OPENCODE_SESSION_ID)"
    )
    p_senden.set_defaults(func=cmd_nachricht_senden)

    p_postfach = befehle.add_parser("postfach", help="Postfach lesen und quittieren")
    postfach_befehle = p_postfach.add_subparsers(dest="postfach_befehl", required=True)
    p_lesen = postfach_befehle.add_parser("lesen", help="Ungelesene Nachrichten anzeigen")
    p_lesen.add_argument("--session", help="Session-ID (Default: OPENCODE_SESSION_ID)")
    p_lesen.set_defaults(func=cmd_postfach_lesen)
    p_quittieren = postfach_befehle.add_parser(
        "quittieren", help="Nachricht nach gelesen/ verschieben"
    )
    p_quittieren.add_argument("datei", help="Dateiname der Nachricht")
    p_quittieren.add_argument("--session", help="Session-ID (Default: OPENCODE_SESSION_ID)")
    p_quittieren.set_defaults(func=cmd_postfach_quittieren)

    p_uebergabe = befehle.add_parser("uebergabe", help="Übergabe an die nächste Session")
    uebergabe_befehle = p_uebergabe.add_subparsers(dest="uebergabe_befehl", required=True)
    p_schreiben = uebergabe_befehle.add_parser(
        "schreiben", help="Übergabe-Abschnitt in der Aufgabe aktualisieren"
    )
    p_schreiben.add_argument("aufgabe", help="Aufgaben-Datei oder Kennung (z. B. A48)")
    p_schreiben.add_argument("--stand", help="Pflichtfeld: Stand")
    p_schreiben.add_argument("--naechster-schritt", help="Pflichtfeld: Nächster Schritt")
    p_schreiben.add_argument("--offene-fragen", help="Pflichtfeld: Offene Fragen")
    p_schreiben.add_argument("--belege", help="Pflichtfeld: Belege")
    p_schreiben.set_defaults(func=cmd_uebergabe_schreiben)

    return parser


def main(argv=None) -> int:
    args = erstelle_parser().parse_args(argv)
    try:
        return args.func(args)
    except SessionFehler as fehler:
        print(f"Fehler: {fehler}", file=sys.stderr)
        return fehler.exit_code
    except OSError as fehler:
        meldung = fehler.strerror or "unbekannter Fehler"
        print(f"Fehler: Dateizugriff fehlgeschlagen ({meldung}).", file=sys.stderr)
        return EXIT_FEHLER
    except Exception:
        print("Fehler: unerwarteter Fehler.", file=sys.stderr)
        return EXIT_FEHLER


if __name__ == "__main__":
    sys.exit(main())
