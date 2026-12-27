"""Print recent purse, coin, fumble, and sell lines. Sends no game command."""
from pathlib import Path
import re

import hunt_loop

lines = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace").splitlines()
plain = [hunt_loop.plain(line) for line in lines]
start = 78900
keys = (
    "purse",
    "moths",
    "dollar",
    "pence",
    "fumble",
    "whoops",
    "sellloot",
    "twenty",
    "cope",
    "no value",
    "cannot sell",
    "from a pocket",
    "on the floor",
    "carrying",
)
for i, line in enumerate(plain[start:], start + 1):
    low = line.lower()
    if any(key in low for key in keys) or line.startswith(">>"):
        print(f"{i}: {line.rstrip()}")
