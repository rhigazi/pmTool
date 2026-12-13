"""Rotationskern für die Wissens-Logs (A58): Parser, Stichtag, Monate, Anker, Split.

Die aktiven Logs ``wissen/log.md`` und ``wissen/entscheidungen/log.md`` werden
an Datums-H2 in Abschnitte zerlegt; alles davor (Titel, Formatkommentar) bleibt
der Kopf. Abschnitte wandern byte-identisch – inklusive Streutext nach einem
Eintrag und CRLF-Zeilenenden. Datums-H2 innerhalb eines Zaun-Blocks (```/~~~)
oder mit kalendarisch ungültigem Datum sind Abschnittstext.

Eintragsdatum ist das Datum der H2, in beiden Formen:

* ``## YYYY-MM-DD`` (Projekt-Log),
* ``## YYYY-MM-DD: Titel`` (Entscheidungslog).

P1 ist der lesende Kern (Parser, Stichtag, Monate, Anker). P2 ergänzt den
mechanischen Split: ``splitte`` verteilt eine aktive Log-Familie an
Eintragsgrenzen in Teile ≤ ``HARTE_GRENZE_BYTES``; alle Teile bleiben aktiv.
Das Modul importiert ``tagesstart`` nicht.
"""

import os
import re
import unicodedata
from datetime import date, datetime
from pathlib import Path

ANKER_MAX = 80
ANKER_FALLBACK = "abschnitt"
HARTE_GRENZE_BYTES = 300 * 1024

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
    """ISO-Datum einer Datums-H2 oder ``None`` (andere ``##`` sind Abschnittstext).

    Nur kalendarisch gültige Daten sind Eintragsgrenzen – ``## 2026-99-99``
    bleibt gewöhnlicher Abschnittstext.
    """
    treffer = _DATUMS_H2.match(zeile.rstrip("\r\n").rstrip())
    if not treffer:
        return None
    try:
        date.fromisoformat(treffer[1])
    except ValueError:
        return None
    return treffer[1]


def _zaun_zustand(zeile, offen):
    """Fence-Zustand nach einer Zeile; die Markerart (```/~~~) wird gemerkt.

    Ein Zaun öffnet mit einer Zeile, die mit ``` oder ~~~ beginnt, und schließt
    nur mit einer Zeile derselben Markerart, die ausschließlich aus Markern
    besteht. Ein Backtick-Zaun öffnet nicht, wenn nach dem Marker-Lauf noch ein
    Backtick folgt (CommonMark: kein Backtick im Info-String) – `` ```code``` ``
    ist Inline-Code. Alles zwischen Zaun-Zeilen ist Code – auch ``## Datum``.
    """
    gestrippt = zeile.strip()
    if offen is None:
        if gestrippt.startswith("```"):
            return None if "`" in gestrippt.lstrip("`") else "```"
        if gestrippt.startswith("~~~"):
            return "~~~"
        return None
    if gestrippt.startswith(offen) and not gestrippt.strip(offen[0]):
        return None
    return offen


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
    zaun = None
    for zeile in _zeilen(text):
        vorheriger_zaun = zaun
        zaun = _zaun_zustand(zeile, zaun)
        datum = (
            None
            if vorheriger_zaun is not None or zaun is not None
            else _datum_der_zeile(zeile)
        )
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
    """Abschnitte mit Eintragsdatum ≤ Stichtag (inklusive Grenze), Reihenfolge bleibt.

    ``stichtag`` ist ISO-Text, ``date`` oder ``datetime``; ein ungültiger
    Stichtag löst ``ValueError`` aus.
    """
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


_FORTSETZUNG = re.compile(r"^(?P<stamm>.+)-(?P<nummer>\d+)\.md$")


def _bytes(text):
    return len(text.encode("utf-8"))


def _verbinde(links, rechts):
    """Hängt Textstücke an; fehlt links der Zeilenumbruch am Ende, wird er ergänzt.

    Der Trenner übernimmt die Zeilenenden des linken Textes (CRLF bleibt CRLF).
    """
    if not links or not rechts or links.endswith("\n"):
        return links + rechts
    trenner = "\r\n" if "\r\n" in links else "\n"
    return links + trenner + rechts


def _familie(pfad):
    """Basisdatei, vorhandene Teile (Teil 1 zuerst) und Familienfehler.

    Eine Fortsetzung ``log-2.md`` gehört zur Familie ``log.md``; Lücken in der
    Nummerierung werden übersprungen, aber nie eine Fremddatei aufgenommen.
    Kollidieren zwei Namen auf derselben Teilnummer (``log-2.md`` und
    ``log-02.md``), gewinnt deterministisch der lexikografisch erste Name und
    die Kollision wird als Fehler gemeldet – statt sie still zu überschreiben.
    """
    pfad = Path(pfad)
    treffer = _FORTSETZUNG.match(pfad.name)
    if treffer and int(treffer["nummer"]) >= 2:
        stamm = treffer["stamm"]
    elif pfad.name.endswith(".md"):
        stamm = pfad.name[:-3]
    else:
        return pfad, ([pfad] if pfad.is_file() else []), []
    basis = pfad.with_name(f"{stamm}.md")
    muster = re.compile(r"^" + re.escape(stamm) + r"(?:-(?P<nummer>\d+))?\.md$")
    gefunden = {}
    fehler = []
    if pfad.parent.is_dir():
        for kind in sorted(pfad.parent.iterdir()):
            if not kind.is_file():
                continue
            passt = muster.match(kind.name)
            if not passt:
                continue
            nummer = int(passt["nummer"]) if passt["nummer"] else 1
            if nummer in gefunden:
                fehler.append(
                    f"Teil {nummer} doppelt vergeben: "
                    f"{gefunden[nummer].name} und {kind.name}"
                )
                continue
            gefunden[nummer] = kind
    return basis, [gefunden[nummer] for nummer in sorted(gefunden)], fehler


def _lese(pfad):
    with open(pfad, "r", encoding="utf-8", newline="") as datei:
        return datei.read()


def _schreibe(pfad, inhalt):
    """Default-Writer: Textmodus ohne Zeilenenden-Übersetzung – Bytes exakt.

    Legt fehlende Zielverzeichnisse an (der injizierte Writer regelt das selbst).
    """
    Path(pfad).parent.mkdir(parents=True, exist_ok=True)
    with open(pfad, "w", encoding="utf-8", newline="") as datei:
        datei.write(inhalt)


def _verteile(kopf, abschnitte, grenze):
    """Packt Abschnitte in Teile ≤ ``grenze``; liefert ``(Teile, Fehler)``.

    Teil 1 beginnt mit dem Kopf, die übrigen Teile enthalten nur Abschnitte.
    Jeder Teil erhält mindestens einen Eintrag (außer einem reinen Kopf-Teil).
    """
    if _bytes(kopf) > grenze:
        return None, f"Kopf überschreitet die harte Grenze ({_bytes(kopf)} B)"
    verteilung = []
    text = kopf
    eintraege = []
    for abschnitt in abschnitte:
        groesse = _bytes(abschnitt["text"])
        if groesse > grenze:
            return None, (
                f"Eintrag {abschnitt['datum']} überschreitet die harte Grenze"
                f" ({groesse} B) – nicht zerlegbar"
            )
        kandidat = _verbinde(text, abschnitt["text"])
        if _bytes(kandidat) > grenze:
            if not eintraege:
                return None, (
                    "Kopf und erster Eintrag überschreiten gemeinsam die harte Grenze"
                )
            verteilung.append({"text": text, "eintraege": eintraege})
            text = ""
            eintraege = []
            kandidat = abschnitt["text"]
        text = kandidat
        eintraege.append(abschnitt)
    verteilung.append({"text": text, "eintraege": eintraege})
    return verteilung, None


def _lese_familie(teil_dateien):
    """Liest alle Teile einer Familie; liefert ``(Texte, Fehler)``."""
    texte = {}
    fehler = []
    for teil in teil_dateien:
        try:
            texte[teil] = _lese(teil)
        except (OSError, UnicodeDecodeError) as lesefehler:
            fehler.append(f"{teil}: nicht lesbar ({lesefehler})")
    return texte, fehler


def _fuehre_zusammen(teil_dateien, texte):
    """Führt die Teile einer Familie zusammen.

    Liefert ``(kopf, abschnitte, eintraege_vorher, fehler)``: Der erste
    vorhandene Kopf gilt; ein abweichender Kopf in einer Fortsetzung ist ein
    Fehler (ein identischer wird still dedupliziert). Abschnitte sind per
    exaktem Text dedupliziert, in Familienreihenfolge.
    """
    kopf = ""
    abschnitte = []
    gesehen = set()
    fehler = []
    vorher = 0
    for teil in teil_dateien:
        teil_kopf, teil_abschnitte = zerlege_log(texte[teil])
        if teil_kopf:
            if not kopf:
                kopf = teil_kopf
            elif teil_kopf != kopf:
                fehler.append(f"{teil}: Fortsetzung enthält einen eigenen Kopf")
        vorher += len(teil_abschnitte)
        for abschnitt in teil_abschnitte:
            if abschnitt["text"] in gesehen:
                continue
            gesehen.add(abschnitt["text"])
            abschnitte.append(abschnitt)
    return kopf, abschnitte, vorher, fehler


def _plane_familie(basis, kopf, abschnitte, alt_texte):
    """Verteilt Abschnitte auf die Teile der Familie.

    Liefert ``(ziele, teile, fehler)``: ``ziele`` ist ``{Pfad: Inhalt}``, ``teile``
    die Report-Liste je Zieldatei (mit Bytes vorher/nachher und Eintragszahl).
    """
    verteilung, fehler = _verteile(kopf, abschnitte, HARTE_GRENZE_BYTES)
    if fehler:
        return None, [], fehler
    ziele = {}
    teile = []
    for nummer, teil in enumerate(verteilung, start=1):
        ziel = basis if nummer == 1 else basis.with_name(f"{basis.stem}-{nummer}.md")
        ziele[ziel] = teil["text"]
        teile.append(
            {
                "datei": str(ziel),
                "teil": nummer,
                "bytes_vorher": _bytes(alt_texte.get(ziel, "")),
                "bytes_nachher": _bytes(teil["text"]),
                "eintraege": len(teil["eintraege"]),
            }
        )
    return ziele, teile, None


def _archiv_familie(verzeichnis, monat):
    """Basisdatei, vorhandene Teile und Fehler einer Monatsarchiv-Familie.

    Schema: ``log-<YYYY-MM>.md``, Fortsetzungen ``log-<YYYY-MM>-2.md`` … –
    Monat plus Teilnummer, damit die App sie später auflisten kann.
    """
    stamm = f"log-{monat}"
    basis = Path(verzeichnis) / f"{stamm}.md"
    muster = re.compile(r"^" + re.escape(stamm) + r"(?:-(?P<nummer>\d+))?\.md$")
    gefunden = {}
    fehler = []
    if Path(verzeichnis).is_dir():
        for kind in sorted(Path(verzeichnis).iterdir()):
            if not kind.is_file():
                continue
            passt = muster.match(kind.name)
            if not passt:
                continue
            nummer = int(passt["nummer"]) if passt["nummer"] else 1
            if nummer in gefunden:
                fehler.append(
                    f"Teil {nummer} doppelt vergeben: "
                    f"{gefunden[nummer].name} und {kind.name}"
                )
                continue
            gefunden[nummer] = kind
    return basis, [gefunden[nummer] for nummer in sorted(gefunden)], fehler


def splitte(pfad, jetzt=None, schreibe=None):
    """Verteilt eine aktive Wissens-Log-Familie mechanisch in Teile ≤ 300 KiB.

    Eingang ist Teil 1 (``log.md``) oder eine Fortsetzung (``log-2.md`` …): alle
    vorhandenen Teile der Familie werden gelesen, ihre Einträge per exaktem Text
    dedupliziert, nach Eintragsdatum absteigend sortiert und an Eintragsgrenzen
    in Teile ≤ ``HARTE_GRENZE_BYTES`` gepackt. Teil 1 trägt den Kopf und den
    neuesten Inhalt, Fortsetzungen heißen ``log-2.md``, ``log-3.md`` … und
    enthalten nur Abschnitte verbatim. Es wird nichts archiviert und nichts
    inhaltlich ausgewählt. Überzählige Fortsetzungen der Familie werden nach
    erfolgreichem Schreiben entfernt; Fremddateien nie.

    ``jetzt`` wird für die einheitliche Signatur mit dem Archivieren akzeptiert
    (der Split braucht keinen Zeitbezug). ``schreibe`` ist ein injizierbarer
    Writer ``(pfad, inhalt)`` für P4; Default ist ein Textwriter, der Zeichen
    und Zeilenenden (CRLF) byte-identisch erhält.

    Liefert den Bericht: ``datei``, ``basis``, ``teile`` (je Teil ``datei``,
    ``teil``, ``bytes_vorher``, ``bytes_nachher``, ``eintraege``), ``entfernt``
    (je Datei ``datei``, ``bytes``), ``eintraege_vorher``, ``eintraege_nachher``,
    ``geschrieben`` und ``fehler``. Ist die Teilung kanonisch und nichts zu
    entfernen, ist der Lauf ein No-op und schreibt nichts. ``eintraege_vorher``
    zählt die vorhandenen Einträge (mit Duplikaten), ``eintraege_nachher`` den
    zusammengeführten Bestand.
    """
    pfad = Path(pfad)
    basis, teil_dateien, familienfehler = _familie(pfad)
    bericht = {
        "datei": str(pfad),
        "basis": str(basis),
        "teile": [],
        "entfernt": [],
        "eintraege_vorher": 0,
        "eintraege_nachher": 0,
        "geschrieben": False,
        "fehler": list(familienfehler),
    }
    if not pfad.is_file():
        bericht["fehler"].append(f"{pfad}: Datei fehlt")
    if bericht["fehler"]:
        return bericht

    alt_texte, lesefehler = _lese_familie(teil_dateien)
    bericht["fehler"].extend(lesefehler)
    if lesefehler:
        return bericht

    kopf, abschnitte, bericht["eintraege_vorher"], kopf_fehler = _fuehre_zusammen(
        teil_dateien, alt_texte
    )
    bericht["fehler"].extend(kopf_fehler)
    abschnitte.sort(key=lambda abschnitt: abschnitt["datum"], reverse=True)
    bericht["eintraege_nachher"] = len(abschnitte)
    # Jeder Fehler bis hier (lesen, Kopfkonflikt) bricht ab, bevor geschrieben
    # oder gelöscht wird.
    if bericht["fehler"]:
        return bericht

    ziele, bericht["teile"], verteilfehler = _plane_familie(
        basis, kopf, abschnitte, alt_texte
    )
    if verteilfehler:
        bericht["fehler"].append(verteilfehler)
        return bericht

    zu_schreiben = [
        (ziel, text) for ziel, text in ziele.items() if alt_texte.get(ziel) != text
    ]
    zu_entfernen = [teil for teil in teil_dateien if teil not in ziele]
    if not zu_schreiben and not zu_entfernen:
        return bericht

    schreiber = schreibe or _schreibe
    for ziel, inhalt in zu_schreiben:
        try:
            schreiber(str(ziel), inhalt)
        except OSError as schreibfehler:
            bericht["fehler"].append(
                f"{ziel}: Schreiben fehlgeschlagen ({schreibfehler})"
            )
            return bericht
        bericht["geschrieben"] = True
    for alt in zu_entfernen:
        try:
            os.remove(alt)
        except OSError as entfernenfehler:
            bericht["fehler"].append(
                f"{alt}: Entfernen fehlgeschlagen ({entfernenfehler})"
            )
            continue
        bericht["geschrieben"] = True
        bericht["entfernt"].append({"datei": str(alt), "bytes": _bytes(alt_texte[alt])})
    return bericht


def archiviere(
    pfad, archiv_verzeichnis, stichtag, jetzt=None, trockenlauf=True, schreibe=None
):
    """Archiviert Einträge einer aktiven Wissens-Log-Familie bis zum Stichtag.

    Eingang ist Teil 1 (``log.md``) oder eine Fortsetzung; alle aktiven Teile
    werden zusammengeführt und per exaktem Text dedupliziert. Einträge mit
    Datum ≤ ``stichtag`` (inklusive) wandern nach Eintragsmonat in Monatsarchive
    unter ``archiv_verzeichnis``: ``log-<YYYY-MM>.md`` mit Fortsetzungen
    ``log-<YYYY-MM>-2.md`` … (Monat plus Teilnummer). Ein vorhandenes Monatsarchiv
    wird fortgeschrieben, nicht überschrieben: vorhandene Einträge + neue
    migrieren, exakt deduplizieren, nach Datum absteigend sortieren und in Teile
    ≤ ``HARTE_GRENZE_BYTES`` packen. Die aktiven Teile werden danach genauso neu
    verteilt; leer gewordene überzählige aktive Fortsetzungen werden erst nach
    erfolgreichem Schreiben entfernt (nur Familienmitglieder).

    Neue Archivteile erhalten keinen Kopf; ein vorhandener Archivkopf bleibt
    byte-identisch erhalten (ein abweichender Kopf zwischen Archivteilen ist ein
    Fehler). ``trockenlauf=True`` (Default) schreibt und löscht nichts, der
    Bericht zeigt nur die geplanten Zieldateien mit Einträgen und Bytes.

    ``stichtag`` ist ISO-Text, ``date`` oder ``datetime``; ein ungültiger
    Stichtag löst ``ValueError`` aus (P6: Exit 2). ``schreibe`` ist ein
    injizierbarer Writer ``(pfad, inhalt)`` für P4; der Default-Writer erhält
    Zeichen und Zeilenenden (CRLF) byte-identisch und legt fehlende
    Zielverzeichnisse an. Eine fehlende Eingabedatei ist kein Fehler (nichts zu
    archivieren, wie T4).

    Bericht: ``datei``, ``basis``, ``archiv``, ``stichtag``, ``trockenlauf``,
    ``aktiv`` und ``archive`` (je Zieldatei ``datei``/``teil``/``bytes_vorher``/
    ``bytes_nachher``/``eintraege``; je Monat zusätzlich ``monat``, ``migriert``
    (aus dem aktiven Bestand entnommen), ``duplikate`` (davon im Archiv schon
    vorhanden) und ``entfernt``), ``entfernt`` (aktive Teile), ``migriert``,
    ``duplikate``, ``eintraege_vorher``/``eintraege_nachher`` (je ``aktiv``,
    ``archiv`` der berührten Monatsarchive und ``gesamt``), ``zaehlprobe_ok``
    (Inhaltsmengen vorher == nachher, ``None`` bei Fehlern), ``geschrieben`` und
    ``fehler``. Vor jedem Schreiben werden alle Fehler gesammelt und der Lauf
    bricht ab.
    """
    grenze = _stichtag_iso(stichtag)
    pfad = Path(pfad)
    archiv_verzeichnis = Path(archiv_verzeichnis)
    basis, teil_dateien, familienfehler = _familie(pfad)
    bericht = {
        "datei": str(pfad),
        "basis": str(basis),
        "archiv": str(archiv_verzeichnis),
        "stichtag": grenze,
        "trockenlauf": trockenlauf,
        "aktiv": [],
        "archive": [],
        "entfernt": [],
        "migriert": 0,
        "duplikate": 0,
        "eintraege_vorher": {"aktiv": 0, "archiv": 0, "gesamt": 0},
        "eintraege_nachher": {"aktiv": 0, "archiv": 0, "gesamt": 0},
        "zaehlprobe_ok": None,
        "geschrieben": False,
        "fehler": list(familienfehler),
    }
    # T4: eine fehlende Datei ist kein Fehler – es gibt nichts zu archivieren.
    if not pfad.is_file() or bericht["fehler"]:
        return bericht

    alt_aktiv, lesefehler = _lese_familie(teil_dateien)
    if lesefehler:
        bericht["fehler"].extend(lesefehler)
        return bericht
    kopf_aktiv, abschnitte_aktiv, vorher_aktiv, kopf_fehler = _fuehre_zusammen(
        teil_dateien, alt_aktiv
    )
    bericht["fehler"].extend(kopf_fehler)

    zu_archivieren = stichtag_filter(abschnitte_aktiv, grenze)
    bleibt = [
        abschnitt for abschnitt in abschnitte_aktiv if abschnitt["datum"] > grenze
    ]
    bleibt.sort(key=lambda abschnitt: abschnitt["datum"], reverse=True)
    monate = gruppiere_nach_monat(zu_archivieren)

    texte_vorher = {abschnitt["text"] for abschnitt in abschnitte_aktiv}
    texte_nachher = {abschnitt["text"] for abschnitt in bleibt}
    alt_bestaende = dict(alt_aktiv)
    archiv_vorher = 0
    archiv_nachher = 0
    zu_schreiben = {}

    for monat, neue in monate.items():
        archiv_basis, archiv_teile, archiv_fehler = _archiv_familie(
            archiv_verzeichnis, monat
        )
        bericht["fehler"].extend(archiv_fehler)
        alt_archiv, archiv_lesefehler = _lese_familie(archiv_teile)
        if archiv_lesefehler:
            bericht["fehler"].extend(archiv_lesefehler)
            continue
        alt_bestaende.update(alt_archiv)
        kopf_archiv, abschnitte_archiv, vorher_archiv, archiv_kopf_fehler = (
            _fuehre_zusammen(archiv_teile, alt_archiv)
        )
        bericht["fehler"].extend(archiv_kopf_fehler)
        archiv_vorher += vorher_archiv
        texte_vorher.update(abschnitt["text"] for abschnitt in abschnitte_archiv)
        bekannt = {abschnitt["text"] for abschnitt in abschnitte_archiv}
        neu = [abschnitt for abschnitt in neue if abschnitt["text"] not in bekannt]
        abschnitte_archiv.extend(neu)
        abschnitte_archiv.sort(key=lambda abschnitt: abschnitt["datum"], reverse=True)
        texte_nachher.update(abschnitt["text"] for abschnitt in abschnitte_archiv)
        ziele, teile, verteilfehler = _plane_familie(
            archiv_basis, kopf_archiv, abschnitte_archiv, alt_archiv
        )
        if verteilfehler:
            bericht["fehler"].append(f"{archiv_basis}: {verteilfehler}")
            continue
        zu_schreiben.update(ziele)
        archiv_nachher += len(abschnitte_archiv)
        bericht["migriert"] += len(neue)
        bericht["duplikate"] += len(neue) - len(neu)
        bericht["archive"].append(
            {
                "monat": monat,
                "migriert": len(neue),
                "duplikate": len(neue) - len(neu),
                "teile": teile,
                "entfernt": [
                    {"datei": str(alt), "bytes": _bytes(alt_archiv[alt])}
                    for alt in archiv_teile
                    if alt not in ziele
                ],
            }
        )

    aktive_ziele, bericht["aktiv"], aktiver_verteilfehler = _plane_familie(
        basis, kopf_aktiv, bleibt, alt_aktiv
    )
    if aktiver_verteilfehler:
        bericht["fehler"].append(f"{basis}: {aktiver_verteilfehler}")
    else:
        zu_schreiben.update(aktive_ziele)
        bericht["entfernt"] = [
            {"datei": str(alt), "bytes": _bytes(alt_aktiv[alt])}
            for alt in teil_dateien
            if alt not in aktive_ziele
        ]

    bericht["eintraege_vorher"] = {
        "aktiv": vorher_aktiv,
        "archiv": archiv_vorher,
        "gesamt": vorher_aktiv + archiv_vorher,
    }
    bericht["eintraege_nachher"] = {
        "aktiv": len(bleibt),
        "archiv": archiv_nachher,
        "gesamt": len(bleibt) + archiv_nachher,
    }
    if bericht["fehler"]:
        return bericht
    bericht["zaehlprobe_ok"] = texte_nachher == texte_vorher

    if trockenlauf:
        return bericht

    schreiber = schreibe or _schreibe
    for ziel, inhalt in zu_schreiben.items():
        if alt_bestaende.get(ziel) == inhalt:
            continue
        try:
            schreiber(str(ziel), inhalt)
        except OSError as schreibfehler:
            bericht["fehler"].append(
                f"{ziel}: Schreiben fehlgeschlagen ({schreibfehler})"
            )
            return bericht
        bericht["geschrieben"] = True
    zu_entfernen = [
        (Path(eintrag["datei"]), eintrag["bytes"]) for eintrag in bericht["entfernt"]
    ]
    for archiv_eintrag in bericht["archive"]:
        zu_entfernen.extend(
            (Path(eintrag["datei"]), eintrag["bytes"])
            for eintrag in archiv_eintrag["entfernt"]
        )
    for alt, _ in zu_entfernen:
        try:
            os.remove(alt)
        except OSError as entfernenfehler:
            bericht["fehler"].append(
                f"{alt}: Entfernen fehlgeschlagen ({entfernenfehler})"
            )
            continue
        bericht["geschrieben"] = True
    return bericht
