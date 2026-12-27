import re
from collections import defaultdict
from pathlib import Path

import area_locations
import hunt_loop
import room_map

def shape(minimap: str) -> str:
    return re.sub(r"[*$@&+%xX]", "#", minimap or "")

def key_of(parsed):
    exits = re.sub(r"\d+m", "", area_locations.norm(parsed["exits"]).rstrip("."))
    return (shape(parsed["minimap"]), exits)

def visits(path: Path):
    if not path.exists():
        return []
    text = hunt_loop.plain(path.read_text(encoding="utf-8", errors="replace"))
    found = []
    for part in re.split(r"(?m)^>> ", text):
        parsed = room_map.room_from_block(part)
        if not parsed:
            continue
        cmd = part.splitlines()[0].strip().strip("'\"") .lower() if part.splitlines() else ""
        found.append((cmd, parsed))
    return found

rows = visits(Path(r"C:\mud\play-console-before-restart.txt")) + visits(Path(r"C:\mud\play-console.txt"))
current = key_of(area_locations.room_from_text(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")))
print("CURRENT KEY")
print(current[0])
print(current[1])

seen = {}
for (_, prev), (cmd, cur) in zip(rows, rows[1:]):
    if cmd != "southeast" or key_of(prev) != current:
        continue
    dest = key_of(cur)
    seen.setdefault(dest, cur)

print("\nDEST KEYS", len(seen))
for dest, parsed in seen.items():
    print("---")
    print(dest[0])
    print("exits", dest[1])
    print(area_locations.clean_brief(parsed["brief"])[:100])
