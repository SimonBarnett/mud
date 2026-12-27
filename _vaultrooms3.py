"""Print Maul and Small Gods room lines for the vault walk."""
from pathlib import Path
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
needles = (
    "southwestern point of the maul",
    "southwestern point",
    "pain in the neck",
    "northeastern end of the maul",
    "somewhere on the maul",
    "street of small gods joins from the south",
    "south side of the plaza of broken moons",
    "barbican to the west",
    "this is the street of small gods",
)
low = text.lower()
for needle in needles:
    at = low.rfind(needle)
    print("===", needle, at)
    if at < 0:
        continue
    print(" ".join(text[max(0, at - 60) : at + 280].split())[:320])
