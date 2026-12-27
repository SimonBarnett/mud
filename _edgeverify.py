import re
from collections import deque
from pathlib import Path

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
    visits.append((cmd, parsed, key(parsed), part))

observed = {}
labels = {}
for prev, cur in zip(visits, visits[1:]):
    labels.setdefault(cur[2], set()).add(area_locations.clean_brief(cur[1]["brief"])[:110])
    if cur[0] in area_locations.DIRS and prev[2] != cur[2]:
        observed.setdefault((prev[2], cur[0]), set()).add(cur[2])

route = "southeast south southeast south south southwest southeast south southeast southeast southeast southwest west southwest west west south".split()
node = visits[-1][2]
print("start:", " | ".join(sorted(labels.get(node, [])))[:140])
for direction in route:
    dests = observed.get((node, direction), set())
    print(f"\n{direction}: observed destinations {len(dests)}")
    for dest in dests:
        print("   exits", dest[1], "::", " | ".join(sorted(labels.get(dest, [])))[:170])
    if len(dests) == 1:
        node = next(iter(dests))
    elif not dests:
        print("   NO DIRECT OBSERVATION")
        break
    else:
        # choose destination matching next? show ambiguity
        node = sorted(dests)[0]

# collisions: same shape+exits with very different descriptions
print("\n=== keys whose descriptions differ strongly ===")
count = 0
for node_key, names in labels.items():
    cleaned = set()
    for name in names:
        name = re.sub(r"^the land is lit up by the eerie light of the [^.]*\.\s*", "", name.lower())
        cleaned.add(name[:45])
    if len(cleaned) > 2:
        count += 1
        if count <= 25:
            print(node_key[1], "::", " || ".join(sorted(cleaned))[:300])
print("ambiguous keys", count, "of", len(labels))
