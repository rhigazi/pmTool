"""Rotationskern für die Wissens-Logs (A58): Parser, Stichtag, Monate, Anker.

Die aktiven Logs ``wissen/log.md`` und ``wissen/entscheidungen/log.md`` werden
an Datums-H2 in Abschnitte zerlegt; alles davor (Titel, Formatkommentar) bleibt
der Kopf. Abschnitte wandern byte-identisch – inklusive Streutext nach einem
Eintrag und CRLF-Zeilenenden.

Eintragsdatum ist das Datum der H2, in beiden Formen:

* ``## YYYY-MM-DD`` (Projekt-Log),
* ``## YYYY-MM-DD: Titel`` (Entscheidungslog).

Dieses Modul ist der Kern von P1: Es liest und rechnet nur – es schreibt nichts
und importiert ``tagesstart`` nicht.
"""

import re
import unicodedata
from datetime import date, datetime

ANKER_MAX = 80
ANKER_FALLBACK = "abschnitt"

_DATUMS_H2 = re.compile(r"^## (\d{4}-\d{2}-\d{2})(?::.*)?$")
_ZEILE = re.compile(r"[^\n]*\n|[^\n]+")
_NICHT_ANKER = re.compile(r"[^a-z0-9]+")
_RAND_BINDESTRICHE = re.compile(r"^-+|-+$")
_ENDE_BINDESTRICHE = re.compile(r"-+$")
_KOMBINIERENDE_ZEICHEN = re.compile(r"[\u0300-\u036f]")


def _zeilen(text):
    """Zerlegt nur an ``\\n`` – ``\\r`` und sonstige Zeichen bleiben unangetastet."""
    return _ZEILE.findall(text)


def _datum_der_zeile(zeile):
    """ISO-Datum einer Datums-H2 oder ``None`` (andere ``##`` sind Abschnittstext)."""
    treffer = _DATUMS_H2.match(zeile.rstrip("\r\n").rstrip())
    return treffer[1] if treffer else None


def zerlege_log(text):
    """Zerlegt einen Log-Text an Datums-H2 in ``(kopf, abschnitte)``.

    ``abschnitte`` ist eine Liste von ``{"monat", "datum", "text"}`` in
    Dateireihenfolge. ``text`` enthält die Überschrift und alles bis zur
    nächsten Datums-H2 byte-identisch; ohne Datums-H2 ist alles Kopf und die
    Abschnittsliste leer (No-op-Voraussetzung für die Rotation).
    """
    kopf_zeilen = []
    abschnitte = []
    aktuell = None
    for zeile in _zeilen(text):
        datum = _datum_der_zeile(zeile)
        if datum is None:
            if aktuell is None:
                kopf_zeilen.append(zeile)
            else:
                aktuell["text"] += zeile
            continue
        aktuell = {"monat": datum[:7], "datum": datum, "text": zeile}
        abschnitte.append(aktuell)
    return "".join(kopf_zeilen), abschnitte


def zaehle_eintraege(text):
    """Zählt die Einträge eines Log-Texts (nur Datums-H2, beide Formen)."""
    return len(zerlege_log(text)[1])


def _stichtag_iso(stichtag):
    if isinstance(stichtag, datetime):
        return stichtag.date().isoformat()
    if isinstance(stichtag, date):
        return stichtag.isoformat()
    return date.fromisoformat(str(stichtag).strip()).isoformat()


def stichtag_filter(abschnitte, stichtag):
    """Abschnitte mit Eintragsdatum ≤ Stichtag (inklusive Grenze), Reihenfolge bleibt."""
    grenze = _stichtag_iso(stichtag)
    return [abschnitt for abschnitt in abschnitte if abschnitt["datum"] <= grenze]


def gruppiere_nach_monat(abschnitte):
    """Gruppiert Abschnitte nach Eintragsmonat: Monate aufsteigend, Einträge in Dateireihenfolge."""
    gruppen = {}
    for abschnitt in abschnitte:
        gruppen.setdefault(abschnitt["monat"], []).append(abschnitt)
    return {monat: gruppen[monat] for monat in sorted(gruppen)}


def erstelle_anker(text):
    """Stabiler Anker aus einem Überschriftentext – Python-Spiegel von A38 (detail.js)."""
    roh = text if isinstance(text, str) else ""
    ersetzt = (
        roh.lower()
        .replace("ä", "ae")
        .replace("ö", "oe")
        .replace("ü", "ue")
        .replace("ß", "ss")
    )
    ersetzt = unicodedata.normalize("NFD", ersetzt)
    ersetzt = _KOMBINIERENDE_ZEICHEN.sub("", ersetzt)
    ersetzt = _NICHT_ANKER.sub("-", ersetzt)
    ersetzt = _RAND_BINDESTRICHE.sub("", ersetzt)
    # Kürzen ohne hängenden Bindestrich; leerer Text bleibt verlinkbar.
    gekuerzt = _ENDE_BINDESTRICHE.sub("", ersetzt[:ANKER_MAX])
    return gekuerzt or ANKER_FALLBACK


def erstelle_anker_vergabe():
    """Anker-Vergabe für ein Dokument: gleiche Titel werden ``-2``, ``-3`` … (A38)."""
    zaehler = {}

    def vergib(text):
        basis = erstelle_anker(text)
        nummer = zaehler.get(basis, 0) + 1
        zaehler[basis] = nummer
        return basis if nummer == 1 else f"{basis}-{nummer}"

    return vergib
