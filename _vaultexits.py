"""Show the exit line and next command after key vault-route rooms."""
from pathlib import Path
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
low = text.lower()
needles = (
    "most southwestern point of the maul",
    "middle of the maul",
    "somewhere on the maul",
    "northeastern end of the maul",
    "northeastern side of the maul",
    "southwest side of the plaza of broken moons",
    "west side of the plaza of broken moons",
    "middle of the plaza of broken moons",
    "street of small gods joins from the south",
    "temple of sandelfon to the northeast",
    "opens out into the barbican plaza",
    "nestled in between",
    "oasis of calm",
)
for needle in needles:
    at = low.rfind(needle)
    print("===", needle)
    if at < 0:
        print("missing")
        continue
    chunk = text[at : at + 900]
    exits = ""
    nxt = ""
    for line in chunk.splitlines():
        flat = " ".join(line.split())
        if "obvious exit" in flat.lower():
            exits = flat
        if flat.startswith(">> '") and flat.endswith("'"):
            nxt = flat[4:-1]
            break
    print(exits)
    print("next", nxt)
