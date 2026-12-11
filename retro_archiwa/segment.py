"""Pilot retrokonwersji: PDF katalogu -> jednostki (sygnatury) ze strukturą opisu + raport walidacji.

python3 segment.py "BPP TOME 09 1706-1881.docx.pdf"  -> units.jsonl, report.txt
Wymaga pdftohtml (poppler). Krok 1: segmentacja i nagłówek fizyczny. Krok 2: tytuł i hierarchia
pozycji (Tom / I. / 1. / –) z zakresami kart i latami.
"""
import html, json, re, subprocess, sys
from collections import defaultdict
from pathlib import Path

ZW = dict.fromkeys(map(ord, "\u200b\u200c\u200d\ufeff"))  # Google Docs wstawia zero-width spaces
SECTION = re.compile(r"^BPP (\d{4})\s*[-–]\s*(\d{4})$")
UNIT = re.compile(r"^(?:BPP )?(\d{4})(?:$|\s+(?=[A-ZŁ][a-ząćęłńóśźż]*[.,]))(.*)")
PAGENO = re.compile(r"^\d{1,3}$")
ACC = re.compile(r"^[Aa]kc\.\s*(.+)")
PHYS = re.compile(r"^(?:Listów|Szt\.|K\.?\s*\d)")  # dalszy ciąg nagłówka w części bez kursywy
TEXT = re.compile(r'<text top="(\d+)" left="(\d+)" width="(\d+)"[^>]*>(.*?)</text>')


def lines_of(pdf):
    """Linie (styl, tekst); styl z fontu: 'i' kursywa (nagłówek), 'b' pogrubienie (tytuł, tom), 'r' reszta.
    pdftohtml zamiast pdftotext, bo trzyma kolejność linii i daje kroje pisma."""
    xml = subprocess.run(["pdftohtml", "-xml", "-i", "-stdout", pdf], capture_output=True, text=True, check=True).stdout
    out = []
    for page in re.findall(r"<page .*?</page>", xml, re.S):
        rows = defaultdict(list)
        for top, left, width, inner in TEXT.findall(page):
            rows[int(top)].append((int(left), int(width), inner))
        merged = []
        for t in sorted(rows):  # kawałki jednej linii różnią się top o 1-3 px (inny krój/rozmiar)
            if merged and t - merged[-1][0] <= 3:
                merged[-1][1].extend(rows[t])
            else:
                merged.append([t, list(rows[t])])
        for _, parts in merged:
            text, styles, end = "", set(), None
            for left, width, inner in sorted(parts):
                t = html.unescape(re.sub(r"<.*?>", "", inner)).translate(ZW)
                if end is not None and left > end + 1:
                    text += " "
                text, end = text + t, left + width
                if t.strip():
                    styles.add("b" if "<b>" in inner else "i" if "<i>" in inner else "r")
            text = re.sub(r"\s+", " ", text).strip()
            if text:
                out.append(("".join(sorted(styles)), text))
    return out


def accept(num, prev):
    """Nagłówek przyjmujemy tylko gdy pasuje do ciągu sygnatur; zwraca (sygnatura, uwaga)."""
    if prev < num <= prev + 3:
        return num, None
    if num - 100 == prev + 1:  # literówka w katalogu: 1946 zamiast 1846
        return prev + 1, f"wydrukowano {num}"
    return None, None


def parse_header(h):
    """Pola opisu fizycznego; formaty różnią się między inwentarzami, więc wszystko opcjonalne."""
    out = {"raw": h}
    if m := re.match(r"([A-ZŁ][^\d]*?)[.,]?\s+(?=\d|ok\.|po |pocz|pierwsz|lata|XX|I+ poł)", h):
        out["languages"] = [x for x in re.split(r"[.,\s]+", m.group(1)) if x]
    if m := re.search(r"(?:ok\. |po )?\d{4}(?:\s*[-–]\s*(?:ok\. )?\d{4})?|(?:pocz\.|I+ poł\.?|pierwsza połowa|pierwsza ćwierć|lata 20-te)?\s*XX w(?:\.|iek[u]?)", h):
        out["dates"] = m.group(0).strip()
    if m := re.search(r"(\d+(?:,\d+)?)\s*[x×]\s*(\d+(?:,\d+)?)\s*cm\.?( i mniej)?", h):
        out["dimensions_cm"] = [float(m.group(1).replace(",", ".")), float(m.group(2).replace(",", "."))]
        out["dimensions_max"] = bool(m.group(3))
    if m := re.search(r"\bK\.?\s*(\d[\d ]*\d|\d)(?:\s*\(([\d+]+)\))?((?:\s*\+\s*\d+)*)", h):
        out["leaves"] = int(m.group(1).replace(" ", ""))
        if m.group(2):
            out["volumes_leaves"] = [int(x) for x in m.group(2).split("+")]
        elif m.group(3):  # "K. 155 +11 + 72 + 52": karty tomów bez sumy
            out["volumes_leaves"] = [out["leaves"]] + [int(x) for x in re.findall(r"\d+", m.group(3))]
            out["leaves"] = sum(out["volumes_leaves"])
    return out


def segment(lines):
    """Jednostka = nagłówek fizyczny (kursywa / linie 'Listów.. K..') -> tytuł (pogrubiony) -> treść."""
    units, section, prev, cur = [], None, 1705, None
    for i, (st, l) in enumerate(lines):
        if PAGENO.match(l):
            continue
        if m := SECTION.match(l):
            section, cur = f"BPP {m.group(1)}-{m.group(2)}", None  # ponytail: wstęp/indeks sekcji nie trafia do żadnej jednostki
            continue
        m = UNIT.match(l)
        sig, note = accept(int(m.group(1)), prev) if m else (None, None)
        if sig:
            cur = {"sig": f"BPP {sig}", "section": section, "line": i + 1, "styled": "i" in st,  # kursywa nagłówka = część z krojami (do ok. 1833)
                   "header": [m.group(2).strip()] if m.group(2).strip() else [], "title": [], "body": [], "phase": "header"}
            if note:
                cur["note"] = note
            units.append(cur)
            prev = sig
        elif cur is not None and (a := ACC.match(l)):
            cur["accession"] = a.group(1).rstrip(".")
            arch = cur["body"][-2:]  # "Archiwum X" bywa łamane na 2 linie
            if arch and arch[-1].startswith("Archiwum"):
                cur["archive"] = cur["body"].pop()
            elif len(arch) == 2 and arch[0].startswith("Archiwum"):
                cur["archive"] = " ".join(arch)
                del cur["body"][-2:]
            cur = None  # stopka zamyka jednostkę: dalej wstęp/indeks sekcji
        elif cur is not None:
            if cur["phase"] == "header":
                if not cur["header"] or st == "i" or PHYS.match(l) or l[0].islower():
                    cur["header"].append(l)
                    continue
                cur["phase"] = "title"
            if cur["phase"] == "title":
                if not MARK.match(l) and (not cur["title"] or (st == "b" if cur["styled"] else title_cont(l))):
                    cur["title"].append(l)
                    continue
                cur["phase"] = "body"
            cur["body"].append(l)
    for u in units:
        if u["section"]:  # 1763-1785 nie mają własnego nagłówka zakresu w tomie
            a, b = map(int, u["section"][4:].split("-"))
            if not a <= int(u["sig"][4:]) <= b:
                u["section"] = None
        u["physical"] = parse_header(" ".join(u.pop("header")))
        u["title"] = " ".join(u["title"])
        u["items"] = structure(u["body"])
        u["body"] = "\n".join(u["body"])
        del u["phase"], u["styled"]
    return units


def title_cont(l):
    """Część bez pogrubień: tytuł łamany na 2 linie, druga zaczyna się małą literą albo to jedno słowo."""
    return l[0].islower() or (" " not in l and not MARK.match(l))


VOL = re.compile(r"^Tom\s+([IVXL]+)\b\.?:?\s*(.*)")
MARKS = [  # poziom hierarchii, wzorzec początku linii -> (etykieta, reszta)
    ("tom", VOL),
    ("I", re.compile(r"^([IVX]+)(?:\.\s*|\s+(?=[A-ZĄĆĘŁŃÓŚŹŻ„\"\[]))(.*)")),
    ("1", re.compile(r"^(\d{1,2})\.\s*(.*)")),
    ("–", re.compile(r"^()[–—-]\s*(.*)")),
]
MARK = re.compile("|".join(f"(?:{r.pattern})" for _, r in MARKS))
KREF = re.compile(r"\bk{1,2}\.?\s*(\d+)v?(?:\s*[-–]\s*(\d+)v?)?(?!\d)")
KANY = re.compile(r"\bk{1,2}(?:\.|\s\d)")  # "k." także bez numeru, "k 4" bez kropki
YEAR = re.compile(r"(?<!\d)(1[89]\d\d|20[0-2]\d)(?!\d)")
UNDATED = re.compile(r"\bb\.?\s?d\b\.?")
HEAD = re.compile(r"^(.+?)\s+(?:\[?(?:ok\.\s*|przed\s|po\s)?(?:1[89]\d\d|20[0-2]\d)|b\.?\s?d\b|k{1,2}\.?\s*\d)")


def facts(text):
    """Karty, lata, liczba sztuk i (dla wpisów typu 'Nazwisko 1905 (2) k. 3-5') część przed datą."""
    f = {"text": text}
    if ks := [[int(a), int(b or a)] for a, b in KREF.findall(text)]:
        f["leaves"] = ks
    if ys := [int(y) for y in YEAR.findall(text)]:
        f["years"] = [min(ys), max(ys)]
    if UNDATED.search(text):
        f["undated"] = True
    if m := re.search(r"\((\d+)\)", text):
        f["count"] = int(m.group(1))
    return f


def entries(text):
    """Wpisy oddzielone półpauzą/pauzą; kawałek bez 'k.' to część następnego wpisu (np. 'L'Union – Compagnie…')."""
    pieces, buf = [], ""
    for p in re.split(r"\s+[–—]\s+", text):
        buf = f"{buf} – {p}" if buf else p
        if KANY.search(p):
            pieces.append(buf)
            buf = ""
    if buf:
        if pieces:
            pieces[-1] += " – " + buf
        else:
            pieces.append(buf)
    out = []
    for p in pieces:
        e = facts(p.strip(" .;–—"))
        if m := HEAD.match(e["text"]):
            e["head"] = m.group(1).rstrip(" ,")
        out.append(e)
    return out


def join(lines, breaks=False):
    """Linie pozycji w tekst; breaks=True: w listach 'Nazwisko … k. 3.' + nowa linia z wielkiej litery = nowy wpis."""
    out = ""
    for l in lines:
        if not out:
            out = l
        elif breaks and out.endswith(".") and re.match(r"[A-ZĄĆĘŁŃÓŚŹŻ„\"\[«]", l):
            out += " – " + l
        else:
            out += " " + l
    return re.sub(r"(\w)-\s(\w)", r"\1-\2", out).strip()  # łamanie "Notre-Dame-des-|Champs"


def structure(body):
    """Płaska lista pozycji z 'path' (np. 'Tom II/I/3'); wpisy listowe z jednej pozycji w 'entries'."""
    items, stack = [], []  # stack: [(poziom, etykieta)]
    for l in body:
        for lvl, (kind, rx) in enumerate(MARKS):
            if (m := rx.match(l)) and not (l.startswith("—") and items):  # "—" na początku linii to separator wpisów
                while stack and stack[-1][0] >= lvl:
                    stack.pop()
                label = f"Tom {m.group(1)}" if kind == "tom" else m.group(1)
                stack.append((lvl, label))
                items.append({"path": "/".join(x for _, x in stack if x), "kind": kind, "lines": [m.group(2)]})
                break
        else:
            if not items:
                items.append({"path": "", "kind": "intro", "lines": []})
            items[-1]["lines"].append(l)
    out = []
    for it in items:
        lines = [x for x in it.pop("lines") if x]
        text = join(lines)
        es = entries(text)
        if len(es) > 1:  # to lista: podział także na łamaniach linii
            text = join(lines, breaks=True)
            intro, rest = "", text
            if m := (re.match(r"^(.*?:)\s*[—–]\s+(.+)$", text) or re.match(r"^(.{0,120}?:)\s+(.+)$", text)):
                if m.group(0)[len(m.group(1)):].lstrip()[:1] in "—–" or not KANY.search(m.group(1)):
                    intro, rest = m.groups()  # "Listy od następujących: A 1905 k. 1 – B …"
            if intro:
                it["text"] = intro
            it["entries"] = entries(rest)
        else:
            it.update(facts(text))
        out.append(it)
    return out


def validate(units):
    """Kontrole, które nic nie kosztują: ciągłość sygnatur, K. vs suma tomów, max k. w treści vs K."""
    out, nums = [], [int(u["sig"][4:]) for u in units]
    missing = sorted(set(range(nums[0], nums[-1] + 1)) - set(nums))
    out.append(f"jednostek: {len(units)}, brak sygnatur: {missing or '-'}")
    for u in units:
        p, sig = u["physical"], u["sig"]
        if u.get("note"):
            out.append(f"{sig}: {u['note']}")
        if not u["title"]:
            out.append(f"{sig}: nie rozpoznano tytułu")
        if "leaves" not in p:
            out.append(f"{sig}: brak liczby kart w nagłówku: {p['raw'][:80]}")
            continue
        if "volumes_leaves" in p and sum(p["volumes_leaves"]) != p["leaves"]:
            out.append(f"{sig}: K. {p['leaves']} != suma tomów {p['volumes_leaves']}")
        ks = [int(x) for x in re.findall(r"\bk{1,2}\.\s*(?:\d+\s*[-–]\s*)?(\d+)", u["body"])]
        top = max(ks, default=0)
        if top > max(p["leaves"], max(p.get("volumes_leaves", [0]))):
            out.append(f"{sig}: najwyższa karta w treści k. {top} > K. {p['leaves']}")
    return out


if __name__ == "__main__":
    pdf = sys.argv[1]
    units = segment(lines_of(pdf))
    here = Path(__file__).parent
    with open(here / "units.jsonl", "w", encoding="utf-8") as f:
        for u in units:
            f.write(json.dumps(u, ensure_ascii=False) + "\n")
    report = validate(units)
    (here / "report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
