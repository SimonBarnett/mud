"""After each arrival on western Pseudopolis Yard, show the next move."""
from pathlib import Path
import hunt_loop as h

text = h.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
lines = text.splitlines()
hits = 0
for i, line in enumerate(lines):
    if "western side of Pseudopolis Yard" not in line:
        continue
    # only count the brief line, not later repeats from look
    window = " ".join(lines[i : i + 12])
    if "obvious exit" not in window.lower() and "obvious exits" not in " ".join(lines[i : i + 18]).lower():
        continue
    nxt = ""
    for later in lines[i : i + 40]:
        flat = later.strip()
        if flat.startswith(">> '") and flat.endswith("'"):
            cmd = flat[4:-1]
            if cmd in {"southeast", "east", "north", "west", "south", "southwest", "northeast", "northwest"}:
                nxt = cmd
                break
    hits += 1
    if hits <= 12 or hits > 0:
        print(f"{hits} next={nxt or '-'}")
print("arrivals", hits)
