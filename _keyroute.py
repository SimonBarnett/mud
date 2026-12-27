import re
from collections import defaultdict, deque
from pathlib import Path

import hunt_loop
import room_map

CREATURE = re.compile(r"[*$@&+%xX]")
DIRS = {
    "north", "northeast", "east", "southeast", "south", "southwest",
    "west", "northwest", "up", "down",
}
BACK = {
    "north": "south", "south": "north", "east": "west", "west": "east",
    "northeast": "southwest", "southwest": "northeast",
    "northwest": "southeast", "southeast": "northwest",
}


def norm_map(minimap: str) -> str:
    lines = [CREATURE.sub("#", line).rstrip() for line in (minimap or "").splitlines()]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines)


def street_for(room, carried: str) -> str:
    named = (room.get("street_name") or "").strip()
    brief = room.get("brief") or ""
    if named:
        return named
    hit = re.search(r"\b(Gods' Collar|Pigsty Hill|Filigree Street|Elm Street|Cheap Street)\b", brief, re.I)
    if hit:
        return hit.group(1)
    return carried


def load_rows():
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
            if street:
                carried = street
            cmd = part.splitlines()[0].strip().strip("'\"").lower() if part.splitlines() else ""
            rows.append((cmd, street, norm_map(room["minimap"]), room, part))
    return rows


def is_store(room, part) -> bool:
    brief = " ".join((room.get("brief") or "").lower().split())
    exits = " ".join((room.get("exits") or "").lower().split())
    low = part.lower()
    if "outside" in brief:
        return False
    if "quaint store on filigree street" in brief and exits == "north":
        return True
    if "general shop on elm street" in brief and exits == "south":
        return True
    if "j. r. hartley" in brief and "general store" in brief and exits == "south":
        return True
    if "pigsty hill" in brief and exits == "west" and "holbrook" in low:
        return True
    if "mrs green" in low and "second-hand" in brief:
        return True
    return False


rows = load_rows()
print("rows", len(rows))
current = rows[-1]
print("current", current[1], current[3]["exits"])
print(current[2])

# map variants for current street+brief start
maps = set()
for cmd, street, mmap, room, part in rows:
    if "people who are wandering around this area of gods' collar" in room["brief"].lower() or "tall brick buildings tower over this part of gods' collar" in room["brief"].lower():
        maps.add(mmap)
print("gods collar room map variants", len(maps))

edges = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
stores = {}
labels = defaultdict(set)
for cmd, street, mmap, room, part in rows:
    key = (street.lower(), mmap)
    labels[key].add(" ".join(room["brief"].split())[:70])
    if is_store(room, part):
        stores[key] = " ".join(room["brief"].split())[:90]

for prev, cur in zip(rows, rows[1:]):
    cmd = cur[0]
    if cmd not in DIRS:
        continue
    src = (prev[1].lower(), prev[2])
    dest = (cur[1].lower(), cur[2])
    if src == dest:
        continue
    if re.search(r"you can'?t go|cannot go|there is no exit|you are unable", cur[4], re.I):
        continue
    edges[src][cmd][dest] += 1
    back = BACK.get(cmd)
    if back and re.search(rf"\b{back}\b", cur[3]["exits"].lower()):
        edges[dest][back][src] += 1

print("stores", len(stores))
for key, brief in stores.items():
    print(" ", key[0], "|", brief)

start = (current[1].lower(), current[2])
queue = deque([(start, [])])
seen = {start}
found = None
while queue:
    here, path = queue.popleft()
    for direction, dests in sorted(edges.get(here, {}).items()):
        dest = max(dests, key=dests.get)
        if dest in seen or direction in ("up", "down"):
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
    print("route", len(found[0]), " ".join(found[0]))
    print("store", stores[found[1]])
    # replay labels
    node = start
    for direction in found[0]:
        dests = edges[node][direction]
        dest = max(dests, key=dests.get)
        print(f"  {direction:10} {dest[0]} | " + " | ".join(sorted(labels[dest]))[:110])
        node = dest
