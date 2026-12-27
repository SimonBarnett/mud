import re
from collections import defaultdict, deque
from pathlib import Path

import area_locations
import hunt_loop
import room_map

DIRS = set(area_locations.DIRS)
STORE_MARKS = area_locations.STORE_MARKS + (
    "general shop on elm street",
    "holbrook",
    "hartley, proprietor",
    "j. r. hartley",
)


def shape(minimap: str) -> str:
    return re.sub(r"[*$@&+%xX]", "#", minimap or "")


def key_of(parsed, with_street=False):
    exits = re.sub(r"\d+m", "", area_locations.norm(parsed["exits"]).rstrip("."))
    base = (shape(parsed["minimap"]), exits)
    if with_street:
        return base + (area_locations.norm(parsed.get("street_name") or ""),)
    return base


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
print("visits", len(rows))

for with_street in (False, True):
    edges = defaultdict(lambda: defaultdict(set))
    labels = defaultdict(set)
    stores = set()
    for cmd, parsed, part in rows:
        key = key_of(parsed, with_street)
        labels[key].add(area_locations.clean_brief(parsed["brief"])[:90])
        brief = area_locations.norm(parsed["brief"])
        if "outside" not in brief and any(mark in brief for mark in STORE_MARKS):
            stores.add(key)
    for (_, prev, _), (cmd, cur, part) in zip(rows, rows[1:]):
        if cmd not in DIRS:
            continue
        src = key_of(prev, with_street)
        dest = key_of(cur, with_street)
        if src == dest:
            continue
        if re.search(r"you can'?t go|cannot go|there is no exit|you are unable", part, re.I):
            continue
        edges[src][cmd].add(dest)

    conflicts = sum(1 for src in edges for dests in edges[src].values() if len(dests) > 1)
    current = key_of(area_locations.room_from_text(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")), with_street)
    print(f"\nwith_street={with_street} rooms={len(labels)} stores={len(stores)} conflict_edges={conflicts}")

    # Route using only unambiguous edges.
    queue = deque([(current, [])])
    seen = {current}
    found = None
    while queue:
        here, path = queue.popleft()
        for direction, dests in sorted(edges.get(here, {}).items()):
            if len(dests) != 1:
                continue
            dest = next(iter(dests))
            if dest in seen or direction in ("up", "down"):
                continue
            step = path + [direction]
            if dest in stores:
                found = (step, dest)
                queue.clear()
                break
            seen.add(dest)
            queue.append((dest, step))
    print("unambiguous reachable", len(seen), "route", None if not found else len(found[0]))
    if found:
        print(" ".join(found[0]))
        print("store", " | ".join(sorted(labels[found[1]]))[:160])

    # Route allowing the most frequent destination on a conflict.
    counts = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    for (_, prev, _), (cmd, cur, part) in zip(rows, rows[1:]):
        if cmd not in DIRS:
            continue
        src = key_of(prev, with_street)
        dest = key_of(cur, with_street)
        if src != dest:
            counts[src][cmd][dest] += 1
    queue = deque([(current, [])])
    seen = {current}
    found = None
    while queue:
        here, path = queue.popleft()
        for direction, dest_counts in sorted(counts.get(here, {}).items()):
            dest = max(dest_counts, key=dest_counts.get)
            if dest in seen or direction in ("up", "down"):
                continue
            step = path + [direction]
            if dest in stores:
                found = (step, dest)
                queue.clear()
                break
            seen.add(dest)
            queue.append((dest, step))
    print("majority reachable", len(seen), "route", None if not found else (len(found[0]), " ".join(found[0])))
    if found:
        print("store", " | ".join(sorted(labels[found[1]]))[:160])

print("\nSTORE BRIEFS")
seen_briefs = set()
for cmd, parsed, part in rows:
    brief = area_locations.norm(parsed["brief"])
    if any(mark in brief for mark in ("holbrook", "hartley", "general shop on elm", "quaint store on filigree", "mrs green")):
        short = brief[:130]
        if short not in seen_briefs:
            seen_briefs.add(short)
            print(short)
