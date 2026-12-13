"""Fragen-Kanal: Fragen und Antworten in Aufgaben-Dateien erkennen (A57).

Konvention (verbindlich, siehe ``AGENTS.md``):

- Fragen stehen im Abschnitt ``# Fragen an die Projektleitung`` als ``Q1``,
  ``Q2``, … – je Frage Kontext, offene Entscheidung, was bis zur Antwort
  weitergeht und eine dokumentierte Default-Annahme.
- Die Projektleitung antwortet direkt unter der Frage
  (``> **Antwort (Mensch, YYYY-MM-DD):** …``) oder über den Mensch-Nachtrag
  der App (``> **Nachtrag (Mensch, YYYY-MM-DD):** …``) mit ``Q<N>``-Bezug.
- Der Worker quittiert die Verarbeitung mit
  ``> **Verarbeitet (Worker, YYYY-MM-DD):** …``.

Reine Textfunktionen – kein Modellaufruf, keine Netzwerkzugriffe.
"""

from __future__ import annotations

import re
from pathlib import Path

FRAGEN_TITEL = "Fragen an die Projektleitung"
NACHTRAEGE_TITEL = "Nachträge"

_UEBERSCHRIFT = re.compile(r"^(?P<raute>#+)\s+(?P<titel>.*?)\s*$")
_FRAGE = re.compile(r"^\s*(?:[-*]+\s*)?Q(?P<nummer>\d+)\b(?P<rest>.*)$", re.IGNORECASE)
_MARKER = re.compile(
    r"^\s*>\s*\*\*(?P<art>Antwort|Verarbeitet|Nachtrag)\s*"
    r"\((?P<autor>[^,)]+?)(?:,\s*(?P<datum>\d{4}-\d{2}-\d{2}))?\):\*\*\s*"
    r"(?P<text>.*)$",
    re.IGNORECASE,
)
_BLOCKQUOTE = re.compile(r"^\s*>\s?(?P<text>.*)$")
_Q_BEZUG = re.compile(r"\bQ(?P<nummer>\d+)\b", re.IGNORECASE)


def _abschnitt(zeilen: list[str], titel: str) -> list[str]:
    """Zeilen des Abschnitts ``# <titel>`` bis zur nächsten Überschrift."""
    gesucht = titel.strip().lower()
    start = None
    for index, zeile in enumerate(zeilen):
        treffer = _UEBERSCHRIFT.match(zeile)
        if treffer is None:
            continue
        if start is None:
            if treffer.group("titel").strip().lower() == gesucht:
                start = index + 1
            continue
        return zeilen[start:index]
    return zeilen[start:] if start is not None else []


def _titel_text(rest: str) -> str:
    """Fragetext ohne führende Markdown-Zeichen (``**Q1:** …`` → ``…``)."""
    return rest.strip().lstrip("*:.)–-").strip().strip("*").strip()


def _marker_bloecke(zeilen: list[str]) -> list[tuple[str, str, str | None, str]]:
    """Alle Marker-Blöcke als ``(art, autor, datum, text)``.

    Folgezeilen eines Blockquotes (``> …``) gehören zum Marker, bis ein neuer
    Marker, ein Nicht-Zitat oder das Abschnittsende kommt.
    """
    bloecke = []
    index = 0
    while index < len(zeilen):
        treffer = _MARKER.match(zeilen[index])
        if treffer is None:
            index += 1
            continue
        inhalt = [treffer.group("text")]
        index += 1
        while index < len(zeilen):
            if _MARKER.match(zeilen[index]):
                break
            zitat = _BLOCKQUOTE.match(zeilen[index])
            if zitat is None:
                break
            inhalt.append(zitat.group("text"))
            index += 1
        text = "\n".join(teil.strip() for teil in inhalt).strip()
        bloecke.append(
            (
                treffer.group("art").lower(),
                treffer.group("autor").strip(),
                treffer.group("datum"),
                text,
            )
        )
    return bloecke


def parse_fragen(text: str) -> list[dict]:
    """Alle Fragen des Fragen-Abschnitts mit Antwort- und Verarbeitungsstatus.

    Jede Frage ist ein dict mit ``nummer``, ``titel``, ``antwort``, ``quelle``
    (``"antwort"``, ``"nachtrag"`` oder ``None``) und ``verarbeitet``.
    """
    if not isinstance(text, str):
        return []
    zeilen = text.splitlines()
    fragen: list[dict] = []
    aktuell = None
    for zeile in _abschnitt(zeilen, FRAGEN_TITEL):
        if _UEBERSCHRIFT.match(zeile):
            aktuell = None
            continue
        treffer = _FRAGE.match(zeile)
        if treffer is not None:
            aktuell = {
                "nummer": int(treffer.group("nummer")),
                "titel": _titel_text(treffer.group("rest")),
                "zeilen": [],
                "antwort": None,
                "quelle": None,
                "verarbeitet": False,
            }
            fragen.append(aktuell)
            continue
        if aktuell is not None:
            aktuell["zeilen"].append(zeile)

    for frage in fragen:
        for art, _autor, _datum, inhalt in _marker_bloecke(frage["zeilen"]):
            if art == "antwort" and frage["antwort"] is None:
                frage["antwort"] = inhalt
                frage["quelle"] = "antwort"
            elif art == "verarbeitet":
                frage["verarbeitet"] = True

    for art, _autor, _datum, inhalt in _marker_bloecke(
        _abschnitt(zeilen, NACHTRAEGE_TITEL)
    ):
        if art != "nachtrag":
            continue
        for treffer in _Q_BEZUG.finditer(inhalt):
            nummer = int(treffer.group("nummer"))
            for frage in fragen:
                if frage["nummer"] == nummer and frage["antwort"] is None:
                    frage["antwort"] = inhalt
                    frage["quelle"] = "nachtrag"
    return fragen


def offene_fragen(fragen: list[dict]) -> list[dict]:
    """Fragen ohne Antwort (direkt oder per Nachtrag)."""
    return [frage for frage in fragen if frage["antwort"] is None]


def beantwortete_unverarbeitete(fragen: list[dict]) -> list[dict]:
    """Fragen mit Antwort, deren Verarbeitung noch nicht quittiert wurde."""
    return [
        frage
        for frage in fragen
        if frage["antwort"] is not None and not frage["verarbeitet"]
    ]


def lies_fragen(pfad: str | Path) -> list[dict]:
    """Fragen einer Aufgaben-Datei (fehlt die Datei → leere Liste)."""
    try:
        text = Path(pfad).read_text(encoding="utf-8")
    except OSError:
        return []
    return parse_fragen(text)
