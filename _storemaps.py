import re
from pathlib import Path

import hunt_loop
import room_map

CREATURE = re.compile(r"[*$@&+%xX]")


def norm_map(minimap: str) -> str:
    lines = [CREATURE.sub("#", line).rstrip() for line in (minimap or "").splitlines()]
    return "\n".join(lines)


text = ""
for path in (Path(r"C:\mud\play-console-before-restart.txt"), Path(r"C:\mud\play-console.txt")):
    if path.exists():
        text += hunt_loop.plain(path.read_text(encoding="utf-8", errors="replace")) + "\n"

want = (
    "quaint store on filigree",
    "large commercial property",
    "general shop on elm",
    "j. r. hartley",
    "pigsty hill",
    "ms holbrook",
)
seen = set()
for part in re.split(r"(?m)^>> ", text):
    room = room_map.room_from_block(part)
    if not room:
        continue
    low = (room["brief"] + "\n" + part).lower()
    if not any(mark in low for mark in want):
        continue
    if "quaint store" not in low and "commercial property" not in low and "elm street" not in low and "hartley" not in low and "holbrook" not in low and "pigsty" not in room["brief"].lower():
        continue
    sig = (room["exits"], norm_map(room["minimap"]), room["brief"][:60])
    if sig in seen:
        continue
    # Keep shop interiors and the rooms immediately named.
    brief = room["brief"].lower()
    if not any(mark in brief or mark in low for mark in ("quaint store", "large commercial property", "general shop on elm", "hartley", "holbrook", "door to the west leads out to pigsty")):
        continue
    seen.add(sig)
    print("EXITS", room["exits"], "STREET", room["street_name"])
    print(norm_map(room["minimap"]))
    print("BRIEF", " ".join(room["brief"].split())[:150])
    print("---")
