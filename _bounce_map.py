"""Map Tump path rooms and the bounced hunt. No game commands."""
from __future__ import annotations

import re
from pathlib import Path

import daftjunk_minimap
import hunt_loop as h
import quow_map

quow_map.load()
dest = "271ca7f16fc1e8eabcb1855adce972e291671c76"
here = "9287d7c0da461831c6e2e89ae3606a5a6786c310"
print("HERE PLACE", quow_map.place_of(here))
print("HERE ROOM", quow_map._rooms.get(here))
print("HERE EXITS", quow_map._exits.get(here))
print("PATH", quow_map.shortest_path(here, dest))

print("\nNEIGHBOURS")
for direction, nxt in sorted((quow_map._exits.get(here) or {}).items()):
    room = quow_map._rooms.get(nxt) or {}
    print(direction, nxt, room.get("name"), room.get("x"), room.get("y"), quow_map._exits.get(nxt))

print("\nNAMED PATH/TUMP")
for room_id, room in quow_map._rooms.items():
    name = (room.get("name") or "").lower()
    if room.get("map_id") == 1 and ("tump" in name or name.startswith("path through")):
        print(room.get("x"), room.get("y"), room.get("name"), room_id, quow_map._exits.get(room_id))

print("\nNEAR 1194,270")
for room_id, room in quow_map._rooms.items():
    if room.get("map_id") != 1:
        continue
    x, y = room.get("x") or 0, room.get("y") or 0
    if abs(x - 1194) <= 40 and abs(y - 270) <= 40:
        print(x, y, room.get("name"), room_id, quow_map._exits.get(room_id))

print("\nROOMS WITH ONLY NE/SW")
count = 0
for room_id, room in quow_map._rooms.items():
    if room.get("map_id") != 1:
        continue
    exits = set((quow_map._exits.get(room_id) or {}).keys())
    if exits == {"ne", "sw"}:
        count += 1
        print(room.get("x"), room.get("y"), room.get("name"), room_id)
print("COUNT", count)

print("\nROOMS WITH NE/SW AND FEW EXITS")
for room_id, room in quow_map._rooms.items():
    if room.get("map_id") != 1:
        continue
    exits = set((quow_map._exits.get(room_id) or {}).keys())
    if "ne" in exits and "sw" in exits and len(exits) <= 3:
        name = (room.get("name") or "").lower()
        if "path" in name or "tump" in name or "park" in name or "gravel" in name:
            print(room.get("x"), room.get("y"), room.get("name"), room_id, exits)

# Reconstruct hunt rooms from console after MAPGO start is hard; take last 80 movement rooms.
text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = h.plain(text)
# Find last hunt-like sequence: look at last 40 direction echoes and following exits.
moves = list(re.finditer(r">> '(north|south|east|west|northeast|northwest|southeast|southwest)'", plain))
print("\nLAST MOVES", len(moves))
for match in moves[-40:]:
    chunk = plain[match.start() : match.start() + 900]
    exits = ""
    found = re.search(r"There (?:is|are)[^.]*obvious exits?: ([^\n.]+)", chunk, re.I)
    if found:
        exits = " ".join(found.group(1).split())
    first = ""
    for line in chunk.splitlines()[1:8]:
        line = line.strip()
        if line and not line.startswith(">>"):
            first = line[:90]
            break
    print(match.group(1), "|", exits, "|", first)

print("\nHUNT CHOICE SIM")
block = daftjunk_minimap.room_block(text)
print("PRINTED", end=" ")
# local import of printed exits via hunt_loop
print(h.exits_of(block))
for direction in ("northeast", "southwest"):
    nxt = (quow_map._exits.get(here) or {}).get(quow_map.COMPASS.get(direction, direction))
    rest = quow_map.shortest_path(nxt, dest) if nxt else None
    print(direction, "->", nxt, "rest", None if rest is None else len(rest), "first", None if not rest else rest[:3])
    if nxt:
        room = quow_map._rooms.get(nxt) or {}
        print("   ", room.get("name"), room.get("x"), room.get("y"), quow_map._exits.get(nxt))
        print("   follow", quow_map.follow_fits(nxt, block) if block else None)
