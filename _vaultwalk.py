"""Print movement commands before each vault arrival."""
from pathlib import Path
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
low = text.lower()
start = 0
found = 0
while True:
    at = low.find("large iron-lined room", start)
    if at < 0:
        break
    found += 1
    chunk = text[max(0, at - 8000) : at]
    cmds = []
    for line in chunk.splitlines():
        flat = line.strip()
        if flat.startswith(">> '") and flat.endswith("'"):
            cmds.append(flat[4:-1])
    moves = [cmd for cmd in cmds if cmd in {
        "north", "south", "east", "west", "northeast", "northwest",
        "southeast", "southwest", "up", "down", "look",
    }]
    if len(moves) >= 8:
        print("ARRIVAL", found, "at", at)
        print(" ".join(moves[-25:]))
        print("---")
    start = at + 20
print("arrivals", found)
