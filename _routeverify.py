import re
from pathlib import Path

import hunt_loop
import room_map
import area_locations

text = hunt_loop.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
old = Path(r"C:\mud\play-console-before-restart.txt")
if old.exists():
    text = hunt_loop.plain(old.read_text(encoding="utf-8", errors="replace")) + "\n" + text
parts = re.split(r"(?m)^>> ", text)

def shape(minimap):
    return re.sub(r"[*$@&+%xX]", "#", minimap)

def key(parsed):
    exits = re.sub(r"\d+m", "", area_locations.norm(parsed["exits"]).rstrip("."))
    return (shape(parsed["minimap"]), exits)

visits = []
for part in parts:
    parsed = room_map.room_from_block(part)
    if not parsed:
        continue
    cmd = part.splitlines()[0].strip().strip("'\"").lower() if part.splitlines() else ""
    visits.append((cmd, parsed, key(parsed), part))

route = "southeast south southeast south south southwest southeast south southeast southeast southeast southwest west southwest west west south".split()

current = visits[-1][2]
# Find historical sequences that start at a room with current key and follow the route.
matches = 0
for start in range(len(visits)):
    if visits[start][2] != current:
        continue
    seq = []
    pos = start
    ok = True
    for direction in route:
        nxt = None
        for j in range(pos + 1, min(pos + 4, len(visits))):
            if visits[j][0] == direction:
                nxt = j
                break
            if visits[j][0] in area_locations.DIRS:
                break
        if nxt is None:
            ok = False
            break
        seq.append(visits[nxt])
        pos = nxt
    if not ok:
        continue
    matches += 1
    if matches > 3:
        break
    print(f"\nHISTORICAL MATCH starting at visit {start}: {area_locations.clean_brief(visits[start][1]['brief'])[:100]}")
    for direction, visit in zip(route, seq):
        brief = area_locations.clean_brief(visit[1]["brief"])[:130]
        print(f"  {direction:10} exits={visit[2][1]:40} {brief}")
print("matches", matches)

print("\ncmds tail:")
cmds = Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()
for line in cmds[-8:]:
    print(repr(line))
