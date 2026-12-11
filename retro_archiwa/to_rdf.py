"""units.jsonl -> docs/data/archives.ttl (schema.org, ten sam graf co objects.ttl).

  ../.venv/bin/python to_rdf.py

Jednostka = schema:ArchiveComponent z sygnaturą (trafia do wyszukiwarki), pozycje opisu = węzły
podrzędne przez schema:hasPart, z bppv:position (kolejność) i bppv:path (Tom/I/1).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT.parent))
from build import BASE, RDF, S, VOC, XSD, add, entity, slug, triples  # noqa: E402
from pyoxigraph import Literal, NamedNode, RdfFormat, serialize  # noqa: E402

OUT = ROOT.parent / "docs" / "data" / "archives.ttl"
# spuścizna → osoba już obecna w grafie; ponytail: tylko Biegas, kolejni twórcy gdy będą mieli węzły
ABOUT = {"Archiwum Bolesława Biegasa": "agent/Q2909319"}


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
    prev = {}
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
    print(f"{len(units)} jednostek, {len(triples)} trójek → {OUT.relative_to(ROOT.parent)}")
