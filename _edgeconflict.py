import re
from pathlib import Path
from collections import defaultdict

import hunt_loop
import room_map
import area_locations

text = hunt_loop.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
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
    visits.append((cmd, parsed, key(parsed)))

dests = defaultdict(lambda: defaultdict(int))
for prev, cur in zip(visits, visits[1:]):
    if cur[0] in area_locations.DIRS and prev[2] != cur[2]:
        dests[(prev[2], cur[0])][cur[2]] += 1

conflicts = [(k, v) for k, v in dests.items() if len(v) > 1]
print("edges", len(dests), "conflicting", len(conflicts))

route = "southeast south southeast south south southwest southeast south southeast southeast southeast southwest west southwest west west south".split()
node = visits[-1][2]
labels = defaultdict(set)
for v in visits:
    labels[v[2]].add(area_locations.clean_brief(v[1]["brief"])[:100])

for direction in route:
    options = dests.get((node, direction), {})
    desc = []
    for dest, n in options.items():
        desc.append(f"x{n} exits[{dest[1]}] " + " / ".join(sorted(labels[dest]))[:120])
    print(direction, " || ".join(desc))
    if options:
        node = max(options, key=options.get)
