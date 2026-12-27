"""Find vault interior room text already seen in the console. Sends no MUD command."""
import re
from pathlib import Path

plain = re.sub(
    r"\x1b\[[0-9;]*m",
    "",
    Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"),
)
needles = (
    "steel-lined",
    "steel locker",
    "square stone",
    "octiron-lined",
    "safety deposit",
    "Free Sitting Birds",
    "Thella",
    "Will is standing",
    "Will waves",
)
low = plain.lower()
for needle in needles:
    at = low.rfind(needle.lower())
    print("===", needle, at)
    if at >= 0:
        print(plain[max(0, at - 250):at + 350])
        print()
