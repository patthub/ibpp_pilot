"""python3 test_segment.py — sprawdza parsowanie struktury na fragmentach z katalogu (bez PDF)."""
from segment import structure, parse_header

h = parse_header("Pol., franc., niem. 1906-1954. 24×35 cm i mniej. K. 108 +117. rps, masz, druk.")
assert h["leaves"] == 225 and h["volumes_leaves"] == [108, 117], h

items = structure([
    "Tom I",
    "I. Dokumenty tożsamości:",
    "1. Dowód tożsamości wystawiony przez gminę Regimin (gub. płocka) na nazwisko Biegalski",
    "1894 k. 1-10, formularz drukarni urzędu gubernialnego, pieczęć.",
    "2. L'Union – Compagnie d'Assurances ubezpieczenia – umowy 1910-1945 (3) k. 1-11.",
    "II. Listy od następujących:",
    "— Altenkirch Alexe bd k. 1-3 – Arnim Elsa, von 1933 k 4, karta wizytowa. —",
    "— Black Franciszek k. 2.",
    "Engelmann Adam 1932 k. 72-73.",
])
assert [i["path"] for i in items] == ["Tom I", "Tom I/I", "Tom I/I/1", "Tom I/I/2", "Tom I/II"], items
assert items[2]["leaves"] == [[1, 10]] and items[2]["years"] == [1894, 1894]
assert "entries" not in items[3], items[3]  # półpauzy w opisie bez 'k.' to nie wpisy
es = items[4]["entries"]
assert [e.get("head") for e in es] == ["Altenkirch Alexe", "Arnim Elsa, von", "Black Franciszek", "Engelmann Adam"], es
assert es[1]["leaves"] == [[4, 4]] and es[0].get("undated")
print("ok")
