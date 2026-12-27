"""Print more live room lines for the Hatchett to vault walk."""
from pathlib import Path
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
needles = (
    "extends north and southwest",
    "extends northwest towards the maul",
    "maul leads northeast",
    "middle of the maul",
    "northeastern side of the maul",
    "west side of the plaza of broken moons",
    "south side of the plaza",
    "street of small gods joins",
    "temple of sandelfon",
    "opens out into the barbican",
    "nestled in between",
    "oasis of calm",
)
low = text.lower()
for needle in needles:
    at = low.rfind(needle)
    print("===", needle, at)
    if at < 0:
        continue
    print(" ".join(text[max(0, at - 40) : at + 260].split())[:300])
