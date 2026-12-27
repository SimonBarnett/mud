"""Show feeding commands and the assess that followed. Sends no MUD command."""
import re
from pathlib import Path

plain = re.sub(
    r"\x1b\[[0-9;]*m",
    "",
    Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"),
)
for needle in ("feed hay", "feed oats", "feed apple", "feed 1 handful of oats", "feed 1 apple"):
    start = 0
    hits = 0
    while hits < 3:
        at = plain.find(">> '" + needle, start)
        if at < 0:
            at = plain.lower().find(needle, start)
        if at < 0:
            break
        print("===", needle, at)
        print(plain[at:at + 280])
        print()
        start = at + len(needle)
        hits += 1
