"""units.jsonl -> docs/data/archives.ttl (schema.org, ten sam graf co objects.ttl).

  ../.venv/bin/python to_rdf.py

Jednostka = schema:ArchiveComponent z sygnaturą (trafia do wyszukiwarki), pozycje opisu = węzły
podrzędne przez schema:hasPart, z bppv:position (kolejność) i bppv:path (Tom/I/1).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT.parent))
from build import BASE, RDF, S, VOC, XSD, add, entity, slug, triples  # noqa: E402
from pyoxigraph import Literal, NamedNode, RdfFormat, serialize  # noqa: E402

OUT = ROOT.parent / "docs" / "data" / "archives.ttl"
# spuścizna → osoba już obecna w grafie; ponytail: tylko Biegas, kolejni twórcy gdy będą mieli węzły
ABOUT = {"Archiwum Bolesława Biegasa": "agent/Q2909319"}
# indeks nazw: tylko wpisy z list korespondencji, wizytówek i podpisów (gdzie 'head' to osoba/instytucja)
CTX = re.compile(r"(Korespondencja|Listy|[Ll]istów|Bruliony|Kopie listów|Wizytówki|[Pp]odpisy|wpisów)")
NAME_OK = re.compile(r"^[A-ZĄĆĘŁŃÓŚŹŻ„\[\"“«]")
NAME_SKIP = re.compile(r"^(NN\b|K\.\s?\d)")
# ponytail: osoba vs instytucja po słowach kluczowych; do poprawy ręcznej w indeks.tsv albo przy uzgadnianiu z VIAF/Wikidata
ORG = re.compile(r"[„“«\"]|\b(Galeri[ea]|Gallery|Société|Soci[ae]ty|Muse?um|Związek|Towarzystwo|Institut[eo]?|Instytut|Bank|Banque|"
                 r"Préfecture|Salon|Académie|Akademia|Accademia|Comité|Komitet|Ministère|Ministerstwo|Konsulat|Ambasada|Association|"
                 r"Editions|Éditions|Club|Union|Fédération|Assemblée|Assemblee|Mairie|Urząd|Redakcja|Compagnie|Ltd|Inc|Fundacja|Centre|Center|Centrum|Musée|Theatre|Théâtre|Teatr|Biblioth[eè]que|Biblioteka|Uniwersytet|Université|University)\b", re.I)


def names(u):
    """Nazwy z wpisów listowych jednostki: 'Kulaszyńska-Couret Zofia do [Jana Szymańskiego]' → 'Kulaszyńska-Couret Zofia'."""
    for it in u["items"]:
        if it.get("entries") and (CTX.search(u["title"]) or CTX.search(it.get("text") or "")):
            for e in it["entries"]:
                h = re.sub(r"\s+do\s.*$", "", e.get("head") or "").strip(" ,;:")
                if NAME_OK.match(h) and not NAME_SKIP.match(h):
                    yield h


def pl(v):
    return Literal(v, language="pl")


def leaves(ranges):
    return ", ".join(f"{a}-{b}" if a != b else str(a) for a, b in ranges)


def item_text(it):
    parts = [it.get("text") or ""] + [e["text"] for e in it.get("entries", [])]
    return " – ".join(p for p in parts if p)


if __name__ == "__main__":
    units = [json.loads(l) for l in open(ROOT / "units.jsonl", encoding="utf-8")]
    # stopka „Archiwum X” bywa pominięta: jednostka dziedziczy archiwum poprzedniej z tej samej sekcji
    prev, index = {}, {}
    for u in units:
        if u["section"] and not u.get("archive") and prev.get("section") == u["section"]:
            u["archive"] = prev.get("archive")
        prev = u
        unit = NamedNode(BASE + u["sig"].replace(" ", "."))
        add(unit, RDF + "type", NamedNode(S + "ArchiveComponent"))
        add(unit, S + "identifier", Literal(u["sig"]))
        if u["title"]:
            add(unit, S + "name", pl(u["title"].rstrip(".:")))
        p = u["physical"]
        if d := p.get("dates"):
            add(unit, S + "dateCreated", Literal(d))
        add(unit, S + "materialExtent", pl(p["raw"]))
        if "leaves" in p:
            add(unit, VOC + "leafCount", Literal(str(p["leaves"]), datatype=NamedNode(XSD + "integer")))
        if archive := u.get("archive"):
            add(unit, S + "isPartOf", entity(f"collection/{slug(archive)}", "Collection", [("pl", archive)]))
            if archive in ABOUT:
                add(unit, S + "about", NamedNode(BASE + ABOUT[archive]))
        for name in set(names(u)):
            index.setdefault(name, set()).add(u["sig"])
            add(unit, S + "mentions", entity(f"name/{slug(name)}", "Organization" if ORG.search(name) else "Person", [(None, name)]))
        for n, it in enumerate(u["items"], 1):
            node = NamedNode(f"{unit.value}/{n}")
            add(unit, S + "hasPart", node)
            add(node, RDF + "type", NamedNode(S + "ArchiveComponent"))
            add(node, VOC + "position", Literal(str(n), datatype=NamedNode(XSD + "integer")))
            if it["path"]:
                add(node, VOC + "path", Literal(it["path"]))
            if text := item_text(it):
                add(node, S + "name", pl(text))
            ks = it.get("leaves") or [k for e in it.get("entries", []) for k in e.get("leaves", [])]
            if ks:
                add(node, VOC + "leaves", Literal(leaves(ks)))
            ys = it.get("years") or [y for e in it.get("entries", []) for y in e.get("years", [])]
            if ys:
                add(node, S + "temporalCoverage", Literal(f"{min(ys)}/{max(ys)}" if min(ys) != max(ys) else str(min(ys))))
    ttl = serialize(triples, format=RdfFormat.TURTLE, prefixes={"schema": S, "xsd": XSD, "bppv": VOC, "bpp": BASE})
    OUT.write_bytes("# WYGENEROWANE przez retro_archiwa/to_rdf.py – nie edytuj ręcznie\n".encode() + ttl)
    with open(ROOT / "indeks.tsv", "w", encoding="utf-8") as f:  # do przeglądu przez katalogujących
        f.write("nazwa\trodzaj\tjednostki\n")
        for name in sorted(index, key=str.lower):
            f.write(f"{name}\t{'instytucja' if ORG.search(name) else 'osoba'}\t{', '.join(sorted(index[name]))}\n")
    print(f"{len(index)} nazw w indeksie → retro_archiwa/indeks.tsv")
    print(f"{len(units)} jednostek, {len(triples)} trójek → {OUT.relative_to(ROOT.parent)}")
