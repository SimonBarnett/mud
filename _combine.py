import re
import sys
from pathlib import Path

sys.path.insert(0, r"C:\mud")
import disc_db

STREETS = [
    "Palace Guard",
    "Patrician's Palace",
    "Upper Broadway",
    "Turnwise Broadway",
    "Widdershins Broadway",
    "God Street",
    "Heroes Street",
    "Short Street",
    "Treacle Mine",
    "Shades",
    "docks",
    "Fish Dock",
    "Ankh Bridge",
    "Mollymog",
    "Dimwell",
    "Ankh Street",
    "Endless Street",
    "Filigree",
    "Sator",
    "Small Gods",
    "Maul",
    "Plaza",
    "Goose",
    "Kicklebury",
    "Tenth Egg",
    "Elm Street",
    "Zephire",
    "Easy Street",
    "Attic Bee",
    "Rime Street",
    "Cheapside",
    "Contract Bridge",
    "New Bridge",
    "Holofernes",
    "Pony",
    "Misbegot",
    "Cable Street",
    "Gleam",
    "Welcome Soap",
    "Brewer",
    "Pleader",
    "Flood",
    "Brass Bridge",
    "Isle of Gods",
    "Hubwards",
    "Limping Gate",
    "Onion Gate",
    "Losing Street",
    "Whopping",
    "Cockbill",
    "Peach Pie",
    "Morpork",
    "Ankh-Morpork",
]


def label(note: str) -> str:
    text = " ".join((note or "").split())
    hits = [name for name in STREETS if name.lower() in text.lower()]
    return ", ".join(hits[:3]) if hits else text[:70]


out = []
for name in ("Ankh", "Morpork"):
    steps = disc_db.load_route(name)
    out.append(f"==== {name} {len(steps)} ====")
    last = ""
    for i, (direction, note) in enumerate(steps, start=1):
        tag = label(note)
        if tag != last or i == 1 or i == len(steps):
            out.append(f"{i:03d} {direction:10} {tag}")
            last = tag
Path(r"C:\mud\_combine_summary.txt").write_text("\n".join(out), encoding="utf-8")
print("LINES", len(out))
