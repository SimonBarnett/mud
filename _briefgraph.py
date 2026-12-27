import re
from collections import deque
from pathlib import Path

import area_locations
import hunt_loop
import room_map

DIRS = set(area_locations.DIRS)


def visits(path: Path):
    if not path.exists():
        return []
    text = hunt_loop.plain(path.read_text(encoding="utf-8", errors="replace"))
    found = []
    for part in re.split(r"(?m)^>> ", text):
        parsed = room_map.room_from_block(part)
        if not parsed:
            continue
        cmd = part.splitlines()[0].strip().strip("'\"").lower() if part.splitlines() else ""
        found.append((cmd, parsed, part))
    return found


rows = visits(Path(r"C:\mud\play-console-before-restart.txt")) + visits(Path(r"C:\mud\play-console.txt"))
edges = {}
stores = set()
names = {}
for cmd, parsed, part in rows:
    name = area_locations.location_name(parsed)[:180]
    names[name] = parsed
    if area_locations.is_store(area_locations.room_key(parsed)):
        stores.add(name)

for (cmd1, prev, _), (cmd2, cur, part) in zip(rows, rows[1:]):
    if cmd2 not in DIRS:
        continue
    src = area_locations.location_name(prev)[:180]
    dest = area_locations.location_name(cur)[:180]
    if not src or not dest or src == dest:
        continue
    if re.search(r"you can'?t go|cannot go|there is no exit|you are unable", part, re.I):
        continue
    edges.setdefault(src, {})
    edges[src].setdefault(cmd2, dest)
    back = area_locations.BACK.get(cmd2)
    if back and re.search(rf"\b{re.escape(back)}\b", area_locations.norm(cur["exits"])):
        edges.setdefault(dest, {})
        edges[dest].setdefault(back, src)

current_room = area_locations.room_from_text(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
current = area_locations.location_name(current_room)[:180]
print("current", current[:140])
print("current in graph", current in edges or current in names)
print("stores", len(stores))
for store in sorted(stores):
    print(" ", store[:120])

queue = deque([(current, [])])
seen = {current}
found = None
while queue:
    here, path = queue.popleft()
    for direction, dest in sorted(edges.get(here, {}).items()):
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
    print("NO STORE")
else:
    print("nearest", len(found[0]), found[1][:140])
    print(" ".join(found[0]))
