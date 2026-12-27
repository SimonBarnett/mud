import re
from collections import defaultdict
from pathlib import Path

import area_locations
import hunt_loop
import room_map

DIRS = set(area_locations.DIRS)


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
        cmd = part.splitlines()[0].strip().strip("'\"").lower() if part.splitlines() else ""
        found.append((cmd, parsed, part))
    return found


rows = visits(Path(r"C:\mud\play-console-before-restart.txt")) + visits(Path(r"C:\mud\play-console.txt"))
counts = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
labels = defaultdict(set)
for cmd, parsed, part in rows:
    labels[key_of(parsed)].add(area_locations.clean_brief(parsed["brief"])[:80])
for (_, prev, _), (cmd, cur, part) in zip(rows, rows[1:]):
    if cmd not in DIRS:
        continue
    src, dest = key_of(prev), key_of(cur)
    if src != dest:
        counts[src][cmd][dest] += 1

current = key_of(area_locations.room_from_text(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")))
route = "southeast south southeast south south southwest southeast south southeast southeast southeast southwest west southwest west west south".split()
node = current
print("START", " | ".join(sorted(labels[node]))[:140])
for direction in route:
    options = counts[node][direction]
    print(f"\n{direction} choices {len(options)}")
    ranked = sorted(options.items(), key=lambda item: -item[1])
    for dest, n in ranked:
        print(f"  x{n} exits[{dest[1]}] " + " | ".join(sorted(labels[dest]))[:150])
    if not ranked:
        break
    node = ranked[0][0]

# How bad are conflicts overall? Count edges where the top destination is not a clear majority.
print("\nCONFLICT SUMMARY")
weak = 0
strong = 0
for src, dirs in counts.items():
    for direction, dests in dirs.items():
        if len(dests) < 2:
            continue
        ranked = sorted(dests.values(), reverse=True)
        if ranked[0] >= ranked[1] * 3 and ranked[0] >= 3:
            strong += 1
        else:
            weak += 1
print("clear majority", strong, "weak or tied", weak)
