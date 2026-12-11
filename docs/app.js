// Wspólne pomocniki dla wszystkich stron.
const BASE = "https://data.bpp.example/id/"; // = BASE w server.py

// --- język: ?lang= (zapamiętany) → wcześniej wybrany → przeglądarka → pl ---
const LANGS = ["pl", "en", "fr"];
const LANG = (() => {
  const url = new URLSearchParams(location.search).get("lang");
  // ponytail: wybór trzyma localStorage; bez niego (tryb prywatny) linki wewnętrzne wracają do języka przeglądarki
  try { if (LANGS.includes(url)) localStorage.setItem("lang", url); } catch {}
  let saved = null;
  try { saved = localStorage.getItem("lang"); } catch {}
  return [url, saved, ...navigator.languages.map(l => l.slice(0, 2))].find(l => LANGS.includes(l)) || "pl";
})();
// kolejność języków etykiet: wybrany, potem angielski, potem polski
const PREF = [...new Set([LANG, "en", "pl"])];

// ponytail: nazwa instytucji na razie tylko po polsku; obiekt per język, gdy będą oficjalne EN/FR
const INST = "Instytut Biblioteka Polska w Paryżu";
const FOOTER_NOTE = {
  pl: `Wersja pilotażowa. Obrazy udostępniane w standardzie <a href="https://iiif.io" target="_blank" rel="noopener">IIIF</a>, metadane jako Linked Open Data.`,
  en: `Pilot version. Images are served using the <a href="https://iiif.io" target="_blank" rel="noopener">IIIF</a> standard, metadata as Linked Open Data.`,
  fr: `Version pilote. Images diffusées selon le standard <a href="https://iiif.io" target="_blank" rel="noopener">IIIF</a>, métadonnées en Linked Open Data.`,
};
const I18N = {
  pl: {
    inst: INST, heroH1: `${INST}<span>.</span>`, footerNote: FOOTER_NOTE.pl,
    homeTitle: `Zbiory cyfrowe – ${INST}`, sparqlTitle: `SPARQL – ${INST}`,
    metaDesc: `Zbiory cyfrowe Instytutu Biblioteka Polska w Paryżu: katalog obiektów ze skanami IIIF i otwartymi danymi.`,
    navCollections: "Zbiory", navOpenData: "Dane otwarte", digital: "Zbiory cyfrowe",
    heroText: "Rzeźby, rękopisy, fotografie i dzieła sztuki z kolekcji Instytutu: skany w wysokiej rozdzielczości (IIIF) i otwarte dane.",
    searchLabel: "Szukaj w zbiorach", searchPlaceholder: "Szukaj: tytuł, twórca, temat, materiał, sygnatura", search: "Szukaj",
    narrow: "Zawęź wyniki", loading: "Wczytywanie…", sort: "Sortuj", sortTitle: "Tytuł A–Z", sortDate: "Data powstania", sortId: "Sygnatura",
    footerSparql: "Dane otwarte i SPARQL", footerDownload: "Pobierz dane (Turtle)", footerRetro: "Retrokonwersja katalogu – dokumentacja",
    facetScan: "Dostępność", withScan: "Ze skanem", facetType: "Rodzaj", facetCreator: "Twórca", facetMaterial: "Materiał", facetDecade: "Okres powstania",
    clearAll: "Wyczyść wszystko", noResults: `Brak wyników. Zmień zapytanie albo <a href="./">wyczyść filtry</a>.`, error: "Błąd",
    object: { one: "obiekt", few: "obiekty", many: "obiektów", other: "obiektu" },
    scan: { one: "skan", few: "skany", many: "skanów", other: "skanu" },
    crumbs: "Ścieżka", scanAria: "Skan", viewerChoice: "Wybór viewera", manifestLink: "Manifest IIIF ↗", manifest: "Manifest ↗",
    description: "Opis", details: "Szczegóły", howToCite: "Jak cytować", copyCite: "Kopiuj cytowanie", copied: "Skopiowano",
    idsData: "Identyfikatory i dane", seeAlso: "Zobacz też", related: "Powiązania", knowledgeGraph: "Graf wiedzy", graphAria: "Graf powiązań",
    allData: "Wszystkie dane rekordu (RDF)", kindObject: "Obiekt", kindUnit: "Jednostka archiwalna", record: "Rekord", sig: "sygn.", shelfmark: "Sygnatura",
    scanBadge: "Skan IIIF", noScan: "Brak skanu", download: "Pobierz", queries: "Zapytania", more: "Więcej: ", all: "Wszystkie →",
    relatedDefault: "Powiązane", contents: "Zawartość", untitled: "[bez tytułu]", viewerFail: "Nie udało się wczytać viewera",
    errInvalid: "niepoprawny identyfikator", errMissing: "nie ma takiego zasobu",
    sparqlH1: "Zapytania SPARQL", sparqlExample: "Dzieła według twórców",
    sparqlIntro: `Wszystkie rekordy są dostępne jako graf wiedzy (schema.org, powiązania z Wikidata i VIAF). Endpoint: <code id="ep"></code> · <a href="data/objects.ttl" download>pobierz cały zbiór (Turtle)</a>`,
    fields: {
      "schema:creator": "Twórca", "schema:dateCreated": "Data powstania", "schema:temporal": "Datowanie", "schema:locationCreated": "Miejsce powstania",
      "schema:artform": "Rodzaj", "schema:material": "Materiał", "schema:artMedium": "Technika", "schema:height": "Wysokość", "schema:width": "Szerokość",
      "schema:depth": "Głębokość", "schema:about": "Temat", "schema:keywords": "Słowa kluczowe", "schema:alternateName": "Inne tytuły",
      "schema:isPartOf": "Kolekcja", "schema:identifier": "Sygnatura", "schema:holdingArchive": "Właściciel", "schema:provider": "Udostępnia",
      "bppv:inscription": "Inskrypcja", "dcterms:provenance": "Proweniencja", "bppv:currentLocation": "Lokalizacja", "schema:citation": "Bibliografia",
      "schema:license": "Prawa", "owl:sameAs": "Zobacz też",
      "schema:materialExtent": "Opis fizyczny", "bppv:leafCount": "Liczba kart", "bppv:path": "Pozycja", "bppv:leaves": "Karty", "schema:mentions": "Osoby i instytucje", "schema:temporalCoverage": "Daty",
    },
    inverse: {
      "schema:creator": "Dzieła", "schema:about": "Obiekty na ten temat", "schema:isPartOf": "Obiekty w kolekcji",
      "schema:locationCreated": "Powstałe w tym miejscu", "schema:holdingArchive": "Obiekty w zbiorach", "schema:provider": "Udostępniane obiekty",
      "schema:hasPart": "Wchodzi w skład", "schema:mentions": "Wzmiankowane w jednostkach",
    },
    types: {
      "schema:Sculpture": "Rzeźba", "schema:Painting": "Obraz", "schema:Photograph": "Fotografia", "schema:Manuscript": "Rękopis",
      "schema:Book": "Książka", "schema:Map": "Mapa", "schema:CreativeWork": "Obiekt", "schema:Person": "Osoba", "schema:Place": "Miejsce",
      "schema:Organization": "Instytucja", "schema:Collection": "Kolekcja", "schema:Thing": "Temat",
      "schema:ArchiveComponent": "Jednostka archiwalna",
    },
  },
  en: {
    inst: INST, heroH1: `${INST}<span>.</span>`, footerNote: FOOTER_NOTE.en,
    homeTitle: `Digital collections – ${INST}`, sparqlTitle: `SPARQL – ${INST}`,
    metaDesc: `Digital collections of the Instytut Biblioteka Polska w Paryżu: a catalogue of objects with IIIF scans and open data.`,
    navCollections: "Collections", navOpenData: "Open data", digital: "Digital collections",
    heroText: "Sculptures, manuscripts, photographs and artworks from the Library's collections: high-resolution scans (IIIF) and open data.",
    searchLabel: "Search the collections", searchPlaceholder: "Search: title, creator, subject, material, shelfmark", search: "Search",
    narrow: "Refine results", loading: "Loading…", sort: "Sort", sortTitle: "Title A–Z", sortDate: "Date created", sortId: "Shelfmark",
    footerSparql: "Open data and SPARQL", footerDownload: "Download data (Turtle)", footerRetro: "Catalogue retroconversion – documentation",
    facetScan: "Availability", withScan: "With scan", facetType: "Type", facetCreator: "Creator", facetMaterial: "Material", facetDecade: "Period",
    clearAll: "Clear all", noResults: `No results. Change your query or <a href="./">clear the filters</a>.`, error: "Error",
    object: { one: "object", other: "objects" },
    scan: { one: "scan", other: "scans" },
    crumbs: "Breadcrumb", scanAria: "Scan", viewerChoice: "Choose viewer", manifestLink: "IIIF manifest ↗", manifest: "Manifest ↗",
    description: "Description", details: "Details", howToCite: "How to cite", copyCite: "Copy citation", copied: "Copied",
    idsData: "Identifiers and data", seeAlso: "See also", related: "Connections", knowledgeGraph: "Knowledge graph", graphAria: "Graph of connections",
    allData: "All record data (RDF)", kindObject: "Object", kindUnit: "Archival unit", record: "Record", sig: "shelfmark", shelfmark: "Shelfmark",
    scanBadge: "IIIF scan", noScan: "No scan", download: "Download", queries: "Queries", more: "More: ", all: "All →",
    relatedDefault: "Related", contents: "Contents", untitled: "[untitled]", viewerFail: "Could not load viewer",
    errInvalid: "invalid identifier", errMissing: "no such resource",
    sparqlH1: "SPARQL queries", sparqlExample: "Works by creator",
    sparqlIntro: `All records are available as a knowledge graph (schema.org, linked to Wikidata and VIAF). Endpoint: <code id="ep"></code> · <a href="data/objects.ttl" download>download the full dataset (Turtle)</a>`,
    fields: {
      "schema:creator": "Creator", "schema:dateCreated": "Date created", "schema:temporal": "Dating", "schema:locationCreated": "Place created",
      "schema:artform": "Type", "schema:material": "Material", "schema:artMedium": "Technique", "schema:height": "Height", "schema:width": "Width",
      "schema:depth": "Depth", "schema:about": "Subject", "schema:keywords": "Keywords", "schema:alternateName": "Other titles",
      "schema:isPartOf": "Collection", "schema:identifier": "Shelfmark", "schema:holdingArchive": "Owner", "schema:provider": "Provided by",
      "bppv:inscription": "Inscription", "dcterms:provenance": "Provenance", "bppv:currentLocation": "Current location", "schema:citation": "Bibliography",
      "schema:license": "Rights", "owl:sameAs": "See also",
      "schema:materialExtent": "Physical description", "bppv:leafCount": "Number of leaves", "bppv:path": "Item", "bppv:leaves": "Leaves", "schema:mentions": "People and institutions", "schema:temporalCoverage": "Dates",
    },
    inverse: {
      "schema:creator": "Works", "schema:about": "Objects on this subject", "schema:isPartOf": "Objects in the collection",
      "schema:locationCreated": "Created here", "schema:holdingArchive": "Objects held", "schema:provider": "Objects provided",
      "schema:hasPart": "Part of", "schema:mentions": "Mentioned in",
    },
    types: {
      "schema:Sculpture": "Sculpture", "schema:Painting": "Painting", "schema:Photograph": "Photograph", "schema:Manuscript": "Manuscript",
      "schema:Book": "Book", "schema:Map": "Map", "schema:CreativeWork": "Object", "schema:Person": "Person", "schema:Place": "Place",
      "schema:Organization": "Institution", "schema:Collection": "Collection", "schema:Thing": "Subject",
      "schema:ArchiveComponent": "Archival unit",
    },
  },
  fr: {
    inst: INST, heroH1: `${INST}<span>.</span>`, footerNote: FOOTER_NOTE.fr,
    homeTitle: `Collections numériques – ${INST}`, sparqlTitle: `SPARQL – ${INST}`,
    metaDesc: `Collections numériques de l'Instytut Biblioteka Polska w Paryżu : catalogue d'objets avec numérisations IIIF et données ouvertes.`,
    navCollections: "Collections", navOpenData: "Données ouvertes", digital: "Collections numériques",
    heroText: "Sculptures, manuscrits, photographies et œuvres d'art des collections de la Bibliothèque : numérisations haute résolution (IIIF) et données ouvertes.",
    searchLabel: "Rechercher dans les collections", searchPlaceholder: "Rechercher : titre, auteur, sujet, matériau, cote", search: "Rechercher",
    narrow: "Affiner les résultats", loading: "Chargement…", sort: "Trier", sortTitle: "Titre A–Z", sortDate: "Date de création", sortId: "Cote",
    footerSparql: "Données ouvertes et SPARQL", footerDownload: "Télécharger les données (Turtle)", footerRetro: "Rétroconversion du catalogue – documentation",
    facetScan: "Disponibilité", withScan: "Avec numérisation", facetType: "Type", facetCreator: "Auteur", facetMaterial: "Matériau", facetDecade: "Période",
    clearAll: "Tout effacer", noResults: `Aucun résultat. Modifiez la recherche ou <a href="./">effacez les filtres</a>.`, error: "Erreur",
    object: { one: "objet", other: "objets" },
    scan: { one: "numérisation", other: "numérisations" },
    crumbs: "Fil d'Ariane", scanAria: "Numérisation", viewerChoice: "Choix de la visionneuse", manifestLink: "Manifeste IIIF ↗", manifest: "Manifeste ↗",
    description: "Description", details: "Détails", howToCite: "Comment citer", copyCite: "Copier la citation", copied: "Copié",
    idsData: "Identifiants et données", seeAlso: "Voir aussi", related: "Liens", knowledgeGraph: "Graphe de connaissances", graphAria: "Graphe des liens",
    allData: "Toutes les données de la notice (RDF)", kindObject: "Objet", kindUnit: "Unité archivistique", record: "Notice", sig: "cote", shelfmark: "Cote",
    scanBadge: "Numérisation IIIF", noScan: "Pas de numérisation", download: "Télécharger", queries: "Requêtes", more: "Voir aussi : ", all: "Tout →",
    relatedDefault: "Associés", contents: "Contenu", untitled: "[sans titre]", viewerFail: "Impossible de charger la visionneuse",
    errInvalid: "identifiant non valide", errMissing: "ressource introuvable",
    sparqlH1: "Requêtes SPARQL", sparqlExample: "Œuvres par auteur",
    sparqlIntro: `Toutes les notices sont disponibles sous forme de graphe de connaissances (schema.org, liens vers Wikidata et VIAF). Endpoint : <code id="ep"></code> · <a href="data/objects.ttl" download>télécharger le jeu de données complet (Turtle)</a>`,
    fields: {
      "schema:creator": "Auteur", "schema:dateCreated": "Date de création", "schema:temporal": "Datation", "schema:locationCreated": "Lieu de création",
      "schema:artform": "Type", "schema:material": "Matériau", "schema:artMedium": "Technique", "schema:height": "Hauteur", "schema:width": "Largeur",
      "schema:depth": "Profondeur", "schema:about": "Sujet", "schema:keywords": "Mots-clés", "schema:alternateName": "Autres titres",
      "schema:isPartOf": "Collection", "schema:identifier": "Cote", "schema:holdingArchive": "Propriétaire", "schema:provider": "Mis à disposition par",
      "bppv:inscription": "Inscription", "dcterms:provenance": "Provenance", "bppv:currentLocation": "Localisation", "schema:citation": "Bibliographie",
      "schema:license": "Droits", "owl:sameAs": "Voir aussi",
      "schema:materialExtent": "Description physique", "bppv:leafCount": "Nombre de feuillets", "bppv:path": "Article", "bppv:leaves": "Feuillets", "schema:mentions": "Personnes et institutions", "schema:temporalCoverage": "Dates",
    },
    inverse: {
      "schema:creator": "Œuvres", "schema:about": "Objets sur ce sujet", "schema:isPartOf": "Objets de la collection",
      "schema:locationCreated": "Créés en ce lieu", "schema:holdingArchive": "Objets conservés", "schema:provider": "Objets mis à disposition",
      "schema:hasPart": "Fait partie de", "schema:mentions": "Mentionné dans",
    },
    types: {
      "schema:Sculpture": "Sculpture", "schema:Painting": "Peinture", "schema:Photograph": "Photographie", "schema:Manuscript": "Manuscrit",
      "schema:Book": "Livre", "schema:Map": "Carte", "schema:CreativeWork": "Objet", "schema:Person": "Personne", "schema:Place": "Lieu",
      "schema:Organization": "Institution", "schema:Collection": "Collection", "schema:Thing": "Sujet",
      "schema:ArchiveComponent": "Unité archivistique",
    },
  },
};
// t("search"), t("object", 5) → forma liczby mnogiej wg reguł języka
const t = (key, n) => {
  const s = I18N[LANG][key] ?? I18N.pl[key] ?? key;
  return typeof s === "object" && n !== undefined ? s[new Intl.PluralRules(LANG).select(n)] ?? s.other : s;
};
const count = (n, key) => `${n} ${t(key, n)}`;

const PREFIXES = {
  schema: "http://schema.org/",
  rdf: "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
  rdfs: "http://www.w3.org/2000/01/rdf-schema#",
  owl: "http://www.w3.org/2002/07/owl#",
  dcterms: "http://purl.org/dc/terms/",
  skos: "http://www.w3.org/2004/02/skos/core#",
  wd: "http://www.wikidata.org/entity/",
  bpp: BASE,
  bppv: BASE.replace("/id/", "/vocab#"), // = VOC w build.py
};
const SPARQL_PREFIXES = Object.entries(PREFIXES).map(([p, u]) => `PREFIX ${p}: <${u}>`).join("\n");
// etykieta = pierwsza dostępna z tych właściwości
const LABEL = "(schema:name|rdfs:label|skos:prefLabel|dcterms:title)";
// wzorzec SPARQL: ?out = etykieta ?s w pierwszym dostępnym języku z PREF, potem dowolna, potem sygnatura
const labelOf = (s, out) => `
  ${PREF.map((l, i) => `OPTIONAL { ${s} ${LABEL} ?${out}_${i} FILTER(LANGMATCHES(LANG(?${out}_${i}), "${l}")) }`).join("\n")}
  OPTIONAL { ${s} ${LABEL} ?${out}_any }
  OPTIONAL { ${s} schema:identifier ?${out}_id }
  BIND(COALESCE(${PREF.map((_, i) => `?${out}_${i}`).join(", ")}, ?${out}_any, ?${out}_id) AS ?${out})`;

async function sparql(query) {
  const r = await fetch("sparql", {
    method: "POST",
    headers: { "Content-Type": "application/sparql-query", Accept: "application/sparql-results+json" },
    body: SPARQL_PREFIXES + "\n" + query,
  });
  if (!r.ok) throw new Error(await r.text());
  // wiersze jako {zmienna: wartość, zmienna_lang: "pl"}
  return (await r.json()).results.bindings.map(b =>
    Object.fromEntries(Object.entries(b).flatMap(([k, v]) => [[k, v.value], ...(v["xml:lang"] ? [[k + "_lang", v["xml:lang"]]] : [])])));
}

const esc = s => String(s ?? "").replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
// zapis prefiksowany do wyświetlania, np. schema:name
const curie = u => { for (const [p, ns] of Object.entries(PREFIXES)) if (u.startsWith(ns)) return `${p}:${u.slice(ns.length)}`; return u; };
// URI z naszej przestrzeni → strona zasobu, inne zostają zewnętrzne
const href = u => (u.startsWith(BASE) ? "resource.html?id=" + encodeURIComponent(u.slice(BASE.length)) : u);
const link = (u, text) => `<a href="${esc(href(u))}"${u.startsWith(BASE) ? "" : ' target="_blank" rel="noopener"'}>${esc(text || curie(u))}</a>`;

// --- prezentacja ---

// etykiety pól (predykat → nazwa); kolejność = kolejność w opisie obiektu
const FIELDS = t("fields");
// relacje odwrotne: kto wskazuje na ten zasób → nagłówek sekcji
const INVERSE = t("inverse");
const TYPES = t("types");
const typeLabel = t => TYPES[curie(t)] || curie(t);

// z wierszy z wartościami w wielu językach zostaw jeden język: wg PREF, a gdy brak – pierwszy
function pickLang(rows, key = "o") {
  const langs = rows.map(r => r[key + "_lang"]).filter(Boolean);
  const lang = PREF.find(l => langs.includes(l)) || langs[0];
  return rows.filter(r => !r[key + "_lang"] || r[key + "_lang"] === lang);
}

// zewnętrzne źródła po nazwie zamiast gołego URL
const SOURCES = { "wikidata.org": "Wikidata", "viaf.org": "VIAF", "id.loc.gov": "Library of Congress", "data.bnf.fr": "BnF" };
const sourceName = u => Object.entries(SOURCES).find(([host]) => u.includes(host))?.[1] || new URL(u).host;

// rekord bez tytułu dostaje etykietę katalogową zamiast powtarzania sygnatury
const UNTITLED = t("untitled");
const titleOf = r => (r.label && r.label !== r.id ? r.label : UNTITLED);

// karta obiektu w siatce (wyniki, inne prace twórcy…)
const card = r => `
  <li class="card">
    <a href="${esc(href(r.s))}">
      <div class="card-img">${r.thumb ? `<img src="${esc(r.thumb)}" alt="" loading="lazy"><span class="badge">${esc(t("scanBadge"))}</span>` : `<span>${esc(t("noScan"))}</span>`}</div>
      <h3>${esc(titleOf(r))}</h3>
      <p class="meta">${esc([r.creator, r.date].filter(Boolean).join(", "))}</p>
      ${r.id ? `<p class="sig">${esc(r.id)}</p>` : ""}
    </a>
  </li>`;
// kolumny SPARQL potrzebne karcie: ?s ?label ?type ?thumb ?creator ?date ?id (z GROUP BY ?s)
const CARD_VARS = `(SAMPLE(?lbl) AS ?label) (SAMPLE(?t) AS ?type) (SAMPLE(?th) AS ?thumb) (SAMPLE(?c) AS ?creator) (SAMPLE(?d) AS ?date) (SAMPLE(?ident) AS ?id)`;
const CARD_WHERE = `
  OPTIONAL { ?s a ?t }
  ${labelOf("?s", "lbl")}
  OPTIONAL { ?s schema:thumbnailUrl ?th }
  OPTIONAL { ?s schema:creator ?cr ${labelOf("?cr", "c")} }
  OPTIONAL { ?s schema:dateCreated ?d }
  OPTIONAL { ?s schema:identifier ?ident }`;


// teksty stron: data-i18n → treść, data-i18n-html → HTML (tylko ze słownika), data-i18n-attr="atrybut:klucz,…"
document.documentElement.lang = LANG;
for (const el of document.querySelectorAll("[data-i18n]")) el.textContent = t(el.dataset.i18n);
for (const el of document.querySelectorAll("[data-i18n-html]")) el.innerHTML = t(el.dataset.i18nHtml);
for (const el of document.querySelectorAll("[data-i18n-attr]"))
  for (const [attr, key] of el.dataset.i18nAttr.split(",").map(p => p.split(":"))) el.setAttribute(attr, t(key));
// przełącznik języka w nagłówku: ten sam adres z innym ?lang=
document.querySelector(".site-nav")?.insertAdjacentHTML("beforeend", LANGS.map(l => {
  const p = new URLSearchParams(location.search);
  p.set("lang", l);
  return `<a class="lang" href="?${esc(p)}" hreflang="${l}" lang="${l}"${l === LANG ? ' aria-current="true"' : ""}>${l.toUpperCase()}</a>`;
}).join(""));
