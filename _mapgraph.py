import re
from collections import deque
from pathlib import Path

import hunt_loop
import room_map
import area_locations

text = hunt_loop.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
old = Path(r"C:\mud\play-console-before-restart.txt")
if old.exists():
    text = hunt_loop.plain(old.read_text(encoding="utf-8", errors="replace")) + "\n" + text

parts = re.split(r"(?m)^>> ", text)
DIRS = set(area_locations.DIRS)


def shape(minimap: str) -> str:
    # Creature and player markers move; keep the drawn streets.
    return re.sub(r"[*$@&+%xX]", "#", minimap)


def key(parsed):
    exits = area_locations.norm(parsed["exits"]).rstrip(".")
    exits = re.sub(r"\d+m", "", exits)
    return (shape(parsed["minimap"]), exits)


visits = []
for part in parts:
    parsed = room_map.room_from_block(part)
    if not parsed:
        continue
    cmd = part.splitlines()[0].strip().strip("'\"") if part.splitlines() else ""
    visits.append((cmd, parsed, key(parsed), part))

edges = {}
labels = {}
stores = set()
for prev, cur in zip(visits, visits[1:]):
    direction = cur[0].lower()
    labels.setdefault(cur[2], set()).add(area_locations.clean_brief(cur[1]["brief"])[:120])
    if area_locations.is_store(area_locations.room_key(cur[1])):
        stores.add(cur[2])
    if direction not in DIRS:
        continue
    if prev[2] == cur[2]:
        continue
    failed = re.search(
        r"you can'?t go|cannot go|there is no exit|you are unable to|is closed|too dark",
        cur[3],
        re.I,
    )
    if failed:
        continue
    edges.setdefault(prev[2], {})
    edges[prev[2]].setdefault(direction, cur[2])
    back = area_locations.BACK.get(direction)
    if back and re.search(rf"\b{re.escape(back)}\b", cur[2][1]):
        edges.setdefault(cur[2], {})
        edges[cur[2]].setdefault(back, prev[2])

for visit in visits:
    labels.setdefault(visit[2], set()).add(area_locations.clean_brief(visit[1]["brief"])[:120])
    if area_locations.is_store(area_locations.room_key(visit[1])):
        stores.add(visit[2])

current = visits[-1][2]
print("current exits:", current[1])
print("current descriptions:")
for label in sorted(labels.get(current, [])):
    print("  ", label)
print("stores identified by map:", len(stores))

FORBIDDEN = (
    "blood alley", "mended drum", "unseen university", "watch house",
    "cellar", "inside the stall", "palace", "temple", "fools",
    "thieves", "jolson",
)


def search(avoid_forbidden):
    queue = deque([(current, [], [])])
    seen = {current}
    while queue:
        node, path, rooms = queue.popleft()
        for direction, dest in sorted(edges.get(node, {}).items()):
            if dest in seen:
                continue
            if direction in ("up", "down", "in", "out"):
                continue
            desc = " | ".join(sorted(labels.get(dest, []))).lower()
            if avoid_forbidden and dest not in stores and any(word in desc for word in FORBIDDEN):
                continue
            seen.add(dest)
            npath = path + [direction]
            nrooms = rooms + [desc]
            if dest in stores:
                return npath, nrooms
            queue.append((dest, npath, nrooms))
    return None, []


for avoid in (True, False):
    path, rooms = search(avoid)
    print(f"\n=== route avoid_forbidden={avoid}: {None if path is None else len(path)} steps ===")
    if path:
        print(" ".join(path))
        for direction, desc in zip(path, rooms):
            print(f"  {direction:10} {desc[:180]}")

# Daytime description of the same map
print("\nDescriptions sharing current map shape:")
for node, names in labels.items():
    if node[0] == current[0] and node[1] == current[1]:
        for name in sorted(names):
            print("  ", name)
