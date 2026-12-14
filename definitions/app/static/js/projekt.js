import { getJson, getJsonLeise, istDateiAntwort, zeigeFehler } from "./api.js";
import {
  erstelleAnkerVergabe,
  parseMarkdown,
  rendereMarkdown,
  springeZuAnker,
  trenneAnker,
} from "./detail.js";

const CONTAINER_ENTSCHEIDUNGEN_ID = "liste-entscheidungen";
const CONTAINER_PROJEKT_ID = "liste-projekt";

const ENTSCHEIDUNGEN_PFAD = "entscheidungen/log.md";
const PROJEKT_LOG_PFAD = "log.md";
const DETAIL_VORSCHLAG = "#/detail/";
const PROJEKT_VORSCHLAG = "#/projekt/";
const PROJEKT_ROUTE = "#/projekt";

const LEER_ENTSCHEIDUNGEN = "Keine Einträge.";
const LEER_UNTERPUNKT = "Keine Inhalte.";
const LEER_ARCHIV = "Keine Einträge.";
const LADE_FEHLER = "Datei konnte nicht geladen werden.";
const FORMAT_FEHLER = "Datei hat ein unerwartetes Format.";
const ARCHIV_FEHLER = "Archiv nicht lesbar.";
const TEIL_FEHLER = "Weiterer Teil nicht lesbar.";
const ZURUECK = "← Zurück zum Projekt";

// A58: Eingeklappte Archivgruppen der Entscheidungen- und Projekt-Ansicht.
const ARCHIV_KLASSE = "archiv-monat";

// Einträge des Entscheidungslogs: `## YYYY-MM-DD: Titel`; Trennzeichen tolerant.
// Der Renderer liefert die Überschrift ohne `##`; der Anker entsteht daraus.
const EINTRAG = /^(\d{4}-\d{2}-\d{2})\s*(?:[:\-–—]\s*)?(.+)$/;

// Projekt-Log: nur das Datum ist Pflicht (`## YYYY-MM-DD`, Titel optional).
const LOG_EINTRAG = /^(\d{4}-\d{2}-\d{2})\s*(?:[:\-–—]\s*)?(.*)$/;

/** Ebene-2-Überschriften mit ihrem A38-Anker in Dateireihenfolge. */
function ueberschriftenEbene2(markdown) {
  const ankerFuer = erstelleAnkerVergabe();
  const ueberschriften = [];

  for (const block of parseMarkdown(markdown)) {
    if (block.art !== "ueberschrift") continue;
    const anker = ankerFuer(block.text);
    if (block.ebene === 2) ueberschriften.push({ text: block.text, anker });
  }
  return ueberschriften;
}

/**
 * Eintrag mit Quelle; `pfad` steht nur am Eintrag, wenn er von der
 * Standardquelle abweicht — bestehende Aufrufe liefern unverändert
 * `{datum, titel, anker}`.
 */
function eintragMitPfad(datum, titel, anker, pfad, standardPfad) {
  const eintrag = { datum, titel, anker };
  if (pfad !== standardPfad) eintrag.pfad = pfad;
  return eintrag;
}

/**
 * Parst die Einträge des Entscheidungslogs in `[{datum, titel, anker}]`; die
 * Reihenfolge entspricht der Datei. Unpassende Zeilen bleiben unberücksichtigt.
 * Die Anker-Vergabe läuft über alle Überschriften — genau wie im Renderer,
 * damit die Verweise auf die tatsächlichen IDs zeigen (A38). `pfad` ist die
 * Quelle der Einträge (A58: aktive Teile und Archivdateien).
 */
export function parseEntscheidungen(markdown, pfad = ENTSCHEIDUNGEN_PFAD) {
  const eintraege = [];

  for (const { text, anker } of ueberschriftenEbene2(markdown)) {
    const treffer = EINTRAG.exec(text);
    if (!treffer) continue;
    const titel = treffer[2].trim();
    if (!titel) continue;
    eintraege.push(eintragMitPfad(treffer[1], titel, anker, pfad, ENTSCHEIDUNGEN_PFAD));
  }
  return eintraege;
}

/**
 * Parst die Einträge des Projekt-Logs (`## YYYY-MM-DD`); der Titel ist optional,
 * weil dort nur datierte Abschnitte stehen. Anker-Vergabe wie in der Ansicht.
 */
export function parseLogEintraege(markdown, pfad = PROJEKT_LOG_PFAD) {
  const eintraege = [];

  for (const { text, anker } of ueberschriftenEbene2(markdown)) {
    const treffer = LOG_EINTRAG.exec(text);
    if (!treffer) continue;
    eintraege.push(eintragMitPfad(treffer[1], treffer[2].trim(), anker, pfad, PROJEKT_LOG_PFAD));
  }
  return eintraege;
}

// Die fünf Projekt-Unterpunkte der Navigation; Pfade relativ zum Bundle-Root.
export const PROJEKT_PUNKTE = [
  { unterpunkt: "konzept", titel: "Konzept", pfad: "projekt/konzept.md" },
  { unterpunkt: "technische-spec", titel: "Technische Spec", pfad: "projekt/technische-spec.md" },
  { unterpunkt: "user-stories", titel: "User Stories", pfad: "projekt/user-stories/index.md" },
  { unterpunkt: "phasen", titel: "Phasen", pfad: "projekt/phasen.md" },
  { unterpunkt: "log", titel: "Log", pfad: "log.md" },
];

/** Liefert den Projekt-Unterpunkt zum Routen-Segment; unbekannt ist `null`. */
export function projektPunkt(unterpunkt) {
  return PROJEKT_PUNKTE.find((punkt) => punkt.unterpunkt === unterpunkt) ?? null;
}

function dateiAnfrage(pfad) {
  return `/api/file?path=${encodeURIComponent(pfad)}`;
}

function erstelleHinweis(text) {
  const hinweis = document.createElement("p");
  hinweis.classList.add("leer");
  hinweis.textContent = text;
  return hinweis;
}

/** Meldet einen fehlenden Container (index.html), statt still zurückzukehren. */
function meldeFehlendenContainer(id) {
  zeigeFehler(`Ansicht nicht verfügbar: Container #${id} fehlt in index.html.`);
}

/** Lädt eine Datei über `GET /api/file`; Fehler zeigt bereits api.js an. */
async function ladeDatei(pfad, ziel) {
  const daten = await getJson(dateiAnfrage(pfad));
  if (daten === null) {
    ziel.replaceChildren(erstelleHinweis(LADE_FEHLER));
    return null;
  }
  if (!istDateiAntwort(daten)) {
    ziel.replaceChildren(erstelleHinweis(FORMAT_FEHLER));
    zeigeFehler(FORMAT_FEHLER);
    return null;
  }
  return daten;
}

/**
 * Lädt einen weiteren Logteil ohne globales Fehlerband (A58); `null` bei
 * Fehler, damit ein unlesbarer Teil die übrige Ansicht nicht mitreißt.
 */
async function ladeTeil(pfad) {
  const daten = await getJsonLeise(dateiAnfrage(pfad));
  return istDateiAntwort(daten) ? daten : null;
}

// --- Entscheidungen --------------------------------------------------------

/** Liste aus Datum und Titel je Eintrag; Klick öffnet das Detail der Quelldatei. */
function erstelleEintragsListe(eintraege, standardPfad) {
  const liste = document.createElement("ul");
  liste.classList.add("liste");
  for (const eintrag of eintraege) {
    const punkt = document.createElement("li");
    const link = document.createElement("a");
    const pfad = eintrag.pfad ?? standardPfad;
    link.href = `${DETAIL_VORSCHLAG}${encodeURIComponent(pfad)}#${eintrag.anker}`;
    link.textContent = eintrag.titel ? `${eintrag.datum}: ${eintrag.titel}` : eintrag.datum;
    punkt.append(link);
    liste.append(punkt);
  }
  return liste;
}

/** Überschrift einer Archivgruppe: Monat und Anzahl der Einträge. */
function archivTitel(monat, anzahl) {
  return `${monat} (${anzahl} ${anzahl === 1 ? "Eintrag" : "Einträge"})`;
}

/**
 * Eingeklappte Gruppe je Archivmonat (`<details>` ohne `open`); aufklappen
 * zeigt die Einträge mit Link in die tatsächliche Archivdatei (A58, A38).
 * Ein unlesbarer Teil ergänzt einen Hinweis, ersetzt die lesbaren Einträge
 * der Geschwisterteile aber nicht.
 */
function erstelleArchivGruppe(monat, eintraege, standardPfad, fehler) {
  const gruppe = document.createElement("details");
  gruppe.classList.add(ARCHIV_KLASSE);

  const titel = document.createElement("summary");
  titel.textContent = archivTitel(monat, eintraege.length);
  gruppe.append(titel);

  if (eintraege.length > 0) {
    gruppe.append(erstelleEintragsListe(eintraege, standardPfad));
  }
  if (fehler) {
    gruppe.append(erstelleHinweis(ARCHIV_FEHLER));
  } else if (eintraege.length === 0) {
    gruppe.append(erstelleHinweis(LEER_ARCHIV));
  }
  return gruppe;
}

/** Liefert die geprüfte Liste aus einer Serverantwort; fehlend heißt leer. */
function listeAus(daten, feld) {
  return Array.isArray(daten[feld]) ? daten[feld] : [];
}

/** Gruppiert Archivteile nach Monat; neueste Monate zuerst (AK-7). */
function gruppiereArchiv(teile) {
  const monate = new Map();
  for (const teil of teile) {
    if (!teil || typeof teil.pfad !== "string") continue;
    if (typeof teil.monat !== "string" || !teil.monat) continue;
    const monat = teil.monat;
    if (!monate.has(monat)) monate.set(monat, []);
    monate.get(monat).push(teil);
  }
  return [...monate.entries()].sort(([links], [rechts]) => rechts.localeCompare(links));
}

/**
 * Baut je Archivmonat eine eingeklappte Gruppe (A58). Ein unlesbarer Teil
 * ergibt einen Hinweis in seiner Gruppe; die aktive Liste bleibt nutzbar.
 */
async function ladeArchivGruppen(teile, parse) {
  const gruppen = [];
  for (const [monat, monatsteile] of gruppiereArchiv(teile)) {
    const eintraege = [];
    let fehler = false;
    for (const teil of monatsteile) {
      const daten = await ladeTeil(teil.pfad);
      if (daten === null) {
        fehler = true;
        continue;
      }
      eintraege.push(...parse(daten.markdown, teil.pfad));
    }
    gruppen.push(erstelleArchivGruppe(monat, eintraege, monatsteile[0].pfad, fehler));
  }
  return gruppen;
}

/** Lädt die aktiven Fortsetzungsteile einer Log-Familie (A58). */
async function ladeAktiveTeile(daten) {
  const teile = [];
  let fehler = false;
  for (const pfad of listeAus(daten, "fortsetzung")) {
    const teil = await ladeTeil(pfad);
    if (teil === null) {
      fehler = true;
      continue;
    }
    teile.push({ pfad, markdown: teil.markdown });
  }
  return { teile, fehler };
}

/** Ansichts-Loader „Entscheidungen": aktive Teile und Archivmonate (A58). */
export async function ladeEntscheidungenAnsicht() {
  const ziel = document.getElementById(CONTAINER_ENTSCHEIDUNGEN_ID);
  if (!ziel) {
    meldeFehlendenContainer(CONTAINER_ENTSCHEIDUNGEN_ID);
    return;
  }

  const daten = await ladeDatei(ENTSCHEIDUNGEN_PFAD, ziel);
  if (daten === null) return;

  const eintraege = parseEntscheidungen(daten.markdown);
  const { teile: aktiveTeile, fehler: teileFehler } = await ladeAktiveTeile(daten);
  for (const teil of aktiveTeile) {
    eintraege.push(...parseEntscheidungen(teil.markdown, teil.pfad));
  }
  const gruppen = await ladeArchivGruppen(listeAus(daten, "archiv"), parseEntscheidungen);

  if (eintraege.length === 0 && gruppen.length === 0 && !teileFehler) {
    ziel.replaceChildren(erstelleHinweis(LEER_ENTSCHEIDUNGEN));
    return;
  }

  const bereich = document.createDocumentFragment();
  if (eintraege.length > 0) {
    bereich.append(erstelleEintragsListe(eintraege, ENTSCHEIDUNGEN_PFAD));
  }
  if (teileFehler) {
    bereich.append(erstelleHinweis(TEIL_FEHLER));
  }
  bereich.append(...gruppen);
  ziel.replaceChildren(bereich);
}

// --- Projekt ---------------------------------------------------------------

function erstelleProjektListe() {
  const liste = document.createElement("ul");
  liste.classList.add("liste");
  for (const punkt of PROJEKT_PUNKTE) {
    const eintrag = document.createElement("li");
    const link = document.createElement("a");
    link.href = `${PROJEKT_VORSCHLAG}${encodeURIComponent(punkt.unterpunkt)}`;
    link.textContent = punkt.titel;
    eintrag.append(link);
    liste.append(eintrag);
  }
  return liste;
}

/**
 * Detail eines Unterpunkts: Titel, gerenderter Inhalt und Rückweg zur Liste.
 * `teile` sind weitere aktive Logteile, `archive` die eingeklappten
 * Archivmonate (A58) — beide folgen dem Hauptinhalt. `teileFehler` ergänzt
 * einen lokalen Hinweis, wenn ein aktiver Teil nicht lesbar war.
 */
function erstelleProjektDetail(punkt, markdown, teile = [], archive = [], teileFehler = false) {
  const bereich = document.createDocumentFragment();

  const titel = document.createElement("h3");
  titel.classList.add("uebersicht-titel");
  titel.textContent = punkt.titel;

  const inhalt = document.createElement("div");
  inhalt.classList.add("detail-inhalt");
  // Befund 8: leere Datei zeigt einen Hinweis statt leerer Fläche.
  const markdownText = typeof markdown === "string" ? markdown.trim() : "";
  inhalt.append(markdownText ? rendereMarkdown(markdown) : erstelleHinweis(LEER_UNTERPUNKT));
  for (const teil of teile) {
    if (typeof teil === "string" && teil.trim()) inhalt.append(rendereMarkdown(teil));
  }
  if (teileFehler) {
    inhalt.append(erstelleHinweis(TEIL_FEHLER));
  }
  inhalt.append(...archive);

  const zurueck = document.createElement("a");
  zurueck.classList.add("knopf");
  zurueck.href = PROJEKT_ROUTE;
  zurueck.textContent = ZURUECK;

  bereich.append(titel, inhalt, zurueck);
  return bereich;
}

/**
 * Ansichts-Loader „Projekt": ohne Unterpunkt die fünf Punkte, mit Unterpunkt
 * dessen Datei als Detail mit gerendertem Inhalt. Beim Log folgen die aktiven
 * Teile inline und je Archivmonat eine eingeklappte Gruppe (A58).
 */
export async function ladeProjektAnsicht({ unterpunkt } = {}) {
  const ziel = document.getElementById(CONTAINER_PROJEKT_ID);
  if (!ziel) {
    meldeFehlendenContainer(CONTAINER_PROJEKT_ID);
    return;
  }

  // A38: `unterpunkt#anker` (z. B. `log#2026-11-16`) springt zum Eintrag.
  const { pfad: name, anker } = trenneAnker(unterpunkt);
  if (!name) {
    ziel.replaceChildren(erstelleProjektListe());
    return;
  }

  const punkt = projektPunkt(name);
  if (!punkt) {
    zeigeFehler(`Unbekannter Unterpunkt: ${name}`);
    ziel.replaceChildren(erstelleHinweis(`Unbekannter Unterpunkt: ${name}`));
    return;
  }

  const daten = await ladeDatei(punkt.pfad, ziel);
  if (daten === null) return;

  const { teile: aktiveTeile, fehler: teileFehler } = await ladeAktiveTeile(daten);
  const teile = aktiveTeile.map((teil) => teil.markdown);
  const archive = await ladeArchivGruppen(listeAus(daten, "archiv"), parseLogEintraege);

  ziel.replaceChildren(erstelleProjektDetail(punkt, daten.markdown, teile, archive, teileFehler));
  springeZuAnker(anker);
}
