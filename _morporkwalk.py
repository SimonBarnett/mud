import re
from pathlib import Path

import disc_db
import hunt_loop
import room_map

DIRS = {
    "north", "northeast", "east", "southeast", "south", "southwest",
    "west", "northwest", "up", "down",
}


def shape(minimap: str) -> str:
    return re.sub(r"[*$@&+%xX]", "#", minimap or "")


def exits_key(exits: str) -> str:
    text = " ".join((exits or "").lower().split()).rstrip(".")
    return re.sub(r"\d+m", "", text)


def visits_from(path: Path):
    if not path.exists():
        return []
    text = hunt_loop.plain(path.read_text(encoding="utf-8", errors="replace"))
    found = []
    for part in re.split(r"(?m)^>> ", text):
        parsed = room_map.room_from_block(part)
        if not parsed:
            continue
        cmd = part.splitlines()[0].strip().strip("'\"").lower() if part.splitlines() else ""
        found.append((cmd, parsed))
    return found


steps = disc_db.load_route("Morpork")
dirs = [direction for direction, _note in steps]
print("route steps", len(dirs))

visits = visits_from(Path(r"C:\mud\play-console-before-restart.txt")) + visits_from(Path(r"C:\mud\play-console.txt"))
moves = [(cmd, parsed) for cmd, parsed in visits if cmd in DIRS]
print("console moves", len(moves), "visits", len(visits))

# Find a run of successful moves matching the Morpork directions.
# A look between moves is ignored because looks are not in moves.
match_at = None
for start in range(0, max(0, len(moves) - len(dirs) + 1)):
    if all(moves[start + i][0] == dirs[i] for i in range(len(dirs))):
        match_at = start
        break
print("full circuit match", match_at)

# Longest prefix match, in case the saved circuit is split across sessions.
best = (0, None)
for start in range(len(moves)):
    n = 0
    while n < len(dirs) and start + n < len(moves) and moves[start + n][0] == dirs[n]:
        n += 1
    if n > best[0]:
        best = (n, start)
print("longest prefix", best)

if match_at is not None:
    stores = []
    for i, (cmd, parsed) in enumerate(moves[match_at: match_at + len(dirs)], start=1):
        brief = " ".join(parsed["brief"].split()).lower()
        if any(mark in brief for mark in ("quaint store", "general shop on elm", "holbrook", "hartley", "general store")):
            stores.append((i, cmd, brief[:120], exits_key(parsed["exits"])))
    print("store arrivals", len(stores))
    for row in stores:
        print(row)
