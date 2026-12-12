#!/usr/bin/env python3
"""Reine Lebendigkeitsprüfung für Arbeitssessions (A46).

Eine Session ist nur dann lebendig, wenn die injizierte Umgebungsprobe den
gespeicherten PID findet **und** die Startzeit sowie die Boot-ID mit dem
Registry-Eintrag übereinstimmen. So werden PID-Wiederverwendung und
Container-Neustarts erkannt. Der Heartbeat ist ein weiches Signal und
entscheidet nie über Lebendigkeit.

Die Funktion greift selbst auf keine Prozesse, Dateien oder die Systemzeit zu;
alles Umgebungsabhängige kommt als ``probe`` und ``jetzt`` herein.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Probe:
    """Ergebnis der Umgebungsabfrage zu einem PID.

    ``prozess_start`` ist die Startzeit aus ``/proc/<pid>/stat`` (Ticks),
    ``boot_id`` die Boot-ID des Containers/Rechners; beide wie in der Registry
    (``session.py``) als Text.
    """

    pid_existiert: bool
    prozess_start: str = ""
    boot_id: str = ""


def _pid(wert) -> int | None:
    """PID als positive Ganzzahl oder ``None`` (fehlend/unbrauchbar)."""
    if isinstance(wert, bool):
        return None
    try:
        pid = int(wert)
    except (TypeError, ValueError):
        return None
    return pid if pid > 0 else None


def _stimmt_ueberein(gespeichert, gemessen) -> bool:
    """Beide Werte vorhanden und gleich (leer = nicht feststellbar = keine Übereinstimmung)."""
    links = str(gespeichert or "").strip()
    rechts = str(gemessen or "").strip()
    return bool(links) and links == rechts


def ist_lebendig(eintrag: dict, probe, jetzt: datetime | None = None) -> bool:
    """Prüft, ob die Session zu ``eintrag`` noch läuft.

    ``probe(pid)`` liefert ein :class:`Probe`-Ergebnis. Lebendig nur bei
    vorhandenem PID **und** übereinstimmender Startzeit **und** Boot-ID; jedes
    einzelne Kriterium kann allein „tot" bedeuten. ``jetzt`` wird für die
    Heartbeat-Altersangabe entgegengenommen und fließt bewusst nicht in die
    Entscheidung ein.
    """
    pid = _pid(eintrag.get("pid"))
    if pid is None:
        return False

    befund = probe(pid)
    if not befund.pid_existiert:
        return False
    if not _stimmt_ueberein(eintrag.get("prozess_start"), befund.prozess_start):
        return False
    return _stimmt_ueberein(eintrag.get("boot_id"), befund.boot_id)
