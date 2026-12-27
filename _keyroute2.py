import re
from collections import defaultdict, deque
from pathlib import Path

import hunt_loop
import room_map

CREATURE = re.compile(r"[*$@&+%xX]")
DIRS = {"north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest"}


def norm_map(minimap: str) -> str:
    return "\n".join(CREATURE.sub("#", line).rstrip() for line in (minimap or "").splitlines()).strip()


def street_for(room, carried):
    named = (room.get("street_name") or "").strip()
    if named:
        return named
    hit = re.search(r"\b(Gods' Collar|Pigsty Hill)\b", room.get("brief") or "", re.I)
    if hit:
        return hit.group(1)
    return carried


def is_store(room, part) -> bool:
    brief = " ".join((room.get("brief") or "").lower().split())
    exits = " ".join((room.get("exits") or "").lower().split())
    low = part.lower()
    if "quaint store on filigree street" in brief and exits == "north":
        return True
    if "general shop on elm street" in brief and exits == "south":
        return True
    if "j. r. hartley" in brief and exits == "south":
        return True
    if exits == "west" and "pigsty hill" in brief and "holbrook" in low:
        return True
    return False


rows = []
carried = ""
for path in (Path(r"C:\mud\play-console-before-restart.txt"), Path(r"C:\mud\play-console.txt")):
    if not path.exists():
        continue
    text = hunt_loop.plain(path.read_text(encoding="utf-8", errors="replace"))
    for part in re.split(r"(?m)^>> ", text):
        room = room_map.room_from_block(part)
        if not room:
            continue
        street = street_for(room, carried)
        carried = street or carried
        cmd = part.splitlines()[0].strip().strip("'\"").lower() if part.splitlines() else ""
        exits = " ".join(room["exits"].lower().split())
        key = (street.lower(), norm_map(room["minimap"]), exits)
        rows.append((cmd, key, room, part))

edges = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
stores = {}
labels = defaultdict(set)
for cmd, key, room, part in rows:
    labels[key].add(" ".join(room["brief"].split())[:64])
    if is_store(room, part):
        stores[key] = " ".join(room["brief"].split())[:80]

for prev, cur in zip(rows, rows[1:]):
    if cur[0] not in DIRS or prev[1] == cur[1]:
        continue
    if re.search(r"you can'?t go|cannot go|there is no exit", cur[3], re.I):
        continue
    edges[prev[1]][cur[0]][cur[1]] += 1

print("stores")
for key, brief in stores.items():
    print(" ", key[0], key[2], brief)
    print("   labels", " || ".join(sorted(labels[key]))[:160])

start = rows[-1][1]
print("start", start[0], start[2])
queue = deque([(start, [])])
seen = {start}
found = None
while queue:
    here, path = queue.popleft()
    for direction, dests in sorted(edges.get(here, {}).items()):
        dest = max(dests, key=dests.get)
        if dest in seen:
            continue
        step = path + [direction]
        if dest in stores:
            found = (step, dest)
            queue.clear()
            break
        seen.add(dest)
        queue.append((dest, step))
print("reachable", len(seen))
if not found:
    print("NO ROUTE")
else:
    print(len(found[0]), " ".join(found[0]))
    print("arrive", stores[found[1]])
    node = start
    for direction in found[0]:
        dest = max(edges[node][direction], key=edges[node][direction].get)
        print(f"  {direction:10} {dest[0]} [{dest[2]}] " + " | ".join(sorted(labels[dest]))[:100])
        node = dest
