"""Show exits for the remaining vault-route rooms."""
from pathlib import Path
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
low = text.lower()
for needle in (
    "northeastern end of the maul",
    "northeastern side of the maul",
    "temple of sandelfon to the northeast",
    "south side of the plaza of broken moons is marked",
    "west side of the plaza of broken moons",
):
    at = low.rfind(needle)
    print("===", needle, at)
    if at < 0:
        continue
    chunk = text[at : at + 1400]
    print(" ".join(chunk.split())[:500])
    print("---")
