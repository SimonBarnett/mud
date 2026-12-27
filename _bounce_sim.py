"""Replay the Tump bounce against hunt_choice. No game commands."""
from __future__ import annotations

import re
from pathlib import Path

import daftjunk_minimap
import hunt_loop as h
import quow_map
import _mapgo

quow_map.load()
dest = "271ca7f16fc1e8eabcb1855adce972e291671c76"
text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = h.plain(text)

# Pull the hunt walk: from the sale-shop leave through the bounce.
# Use the last 90 direction echoes and the room printed after each.
moves = list(re.finditer(r">> '(north|south|east|west|northeast|northwest|southeast|southwest)'", plain))
print("TOTAL MOVES", len(moves))

def room_after(match) -> tuple[str, str, str]:
    chunk = plain[match.end() : match.end() + 1200]
    exits = ""
    found = re.search(r"There (?:is|are)[^.]*obvious exits?: ([^\n.]+)", chunk, re.I)
    if found:
        exits = " ".join(found.group(1).split())
    grass = ""
    g = re.search(r"grass area spreads out\s+to ([^.]+)\.", chunk, re.I)
    if g:
        grass = " ".join(g.group(1).split())
    kind = "gravel" if "gravel path winding through the Tump" in chunk else ""
    if not kind:
        first = ""
        for line in chunk.splitlines():
            line = re.sub(r"^[\s.E0+@h]+", "", line).strip()
            if line and not line.startswith(">>") and "obvious exit" not in line.lower():
                first = line[:80]
                break
        kind = first
    return exits, grass, kind

print("\nLAST 90")
rows = []
for match in moves[-90:]:
    exits, grass, kind = room_after(match)
    rows.append((match.group(1), exits, grass, kind))
    print(f"{match.group(1):10} | {exits:28} | {kind}")

print("\nBOUNCE WINDOW")
# Find first gravel path in the last 90
start = next(i for i, row in enumerate(rows) if row[3] == "gravel")
for i, row in enumerate(rows[start:], start=start):
    print(i, row[0], "|", row[1], "|", row[2][:70])

# Simulate hunt_choice if placement follows Quow neighbours from the
# room before the first gravel step. First recover that start by walking
# current fix backward is hard; instead start from current fix and walk
# the last few bounce moves backward using reverse exits.
fix = daftjunk_minimap.locate(text)
here = fix.get("room_id") or ""
print("\nCURRENT", here, quow_map.place_of(here))

# Walk the bounce cycle from current room using live printed exits of
# the last rooms, updating here_id the same way do_hunt does.
print("\nSIM FROM CURRENT, last=northeast")
room_text = (
    "This is a small gravel path winding through the Tump. "
    "There are two obvious exits: northeast and southwest."
)
last = "northeast"
sim_id = here
for step in range(8):
    direction, remain = _mapgo.hunt_choice(sim_id, dest, room_text, last)
    nxt = _mapgo.quow_neighbour(sim_id, direction) if direction else ""
    place = quow_map.place_of(nxt) or {}
    print(
        f"  at {sim_id[:8]} last={last:10} choice={direction:10} remain={remain} "
        f"-> {nxt[:8]} {place.get('name')} {place.get('x')},{place.get('y')}"
    )
    if not direction:
        break
    # After SW from a NE/SW room the live next room may print west/northeast.
    # Alternate the two observed live rooms the way the console did.
    if direction == "southwest" and "west and northeast" not in room_text and step % 2 == 1:
        room_text = (
            "This is a small gravel path winding through the Tump. "
            "There are two obvious exits: west and northeast."
        )
    else:
        room_text = (
            "This is a small gravel path winding through the Tump. "
            "There are two obvious exits: northeast and southwest."
        )
    sim_id = nxt or sim_id
    last = direction

print("\nLENGTHS along path rooms")
for room_id in (
    "9287d7c0da461831c6e2e89ae3606a5a6786c310",
    "406334106e389bb7eb78c60ff281f9d70d6b118d",
    "7c875531923e374d1c3f428021285cdc478b06c6",
    "6d41ef329d54f2dcd349da2a043a42585b4843f4",
    "bd432eb6980c31fdf73dcc0912b53a714b30dbcd",
):
    place = quow_map.place_of(room_id) or {}
    path = quow_map.shortest_path(room_id, dest) or []
    print(room_id[:8], place.get("x"), place.get("y"), "len", len(path), "first", path[:4])
    for direction in ("northeast", "southwest", "west", "east", "northwest"):
        nxt = _mapgo.quow_neighbour(room_id, direction)
        if not nxt:
            continue
        rest = quow_map.shortest_path(nxt, dest)
        print("   ", direction, "rest", None if rest is None else len(rest) + 1, "nxt", (quow_map.place_of(nxt) or {}).get("name"))

print("\nFOLLOW FITS current block")
block = daftjunk_minimap.room_block(text)
print("printed", quow_map.printed_exits(block))
print("exits_agree here", quow_map.exits_agree(here, block))
print("street_fits here", quow_map.street_fits(here, block))
print("follow here", quow_map.follow_fits(here, block))
for direction in ("northeast", "southwest"):
    nxt = _mapgo.quow_neighbour(here, direction)
    print(direction, "agree", quow_map.exits_agree(nxt, block), "street", quow_map.street_fits(nxt, block), "follow", quow_map.follow_fits(nxt, block))
