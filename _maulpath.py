"""Show the walked command after arriving on late Maul and plaza rooms."""
from pathlib import Path
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
low = text.lower()
for needle in (
    "somewhere on the maul",
    "northeastern end of the maul",
    "southwestern side of the plaza",
    "southwest side of the plaza of broken moons",
    "the plaza lies to the east",
    "street of small gods joins from the south",
    "wall to the south belongs",
):
    at = low.rfind(needle)
    print("===", needle, at)
    if at < 0:
        continue
    chunk = text[at : at + 1600]
    exits = []
    nxt = ""
    for line in chunk.splitlines()[1:]:
        flat = " ".join(line.split())
        if "obvious exit" in flat.lower() or flat.lower().startswith("southwest") or "exits:" in flat.lower():
            exits.append(flat)
        if flat.startswith(">> '") and flat.endswith("'"):
            nxt = flat[4:-1]
            break
    print(" | ".join(exits)[:240])
    print("next", nxt)
