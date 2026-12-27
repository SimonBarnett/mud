"""Find the Body Street room matching the live exits. No commands."""
from __future__ import annotations

import quow_map

quow_map.load()
print("NEAR", )
for room_id, room in quow_map._rooms.items():
    if room.get("map_id") != 1:
        continue
    name = (room.get("name") or "")
    if "body street" in name.lower() or (abs((room.get("x") or 0) - 326) <= 20 and abs((room.get("y") or 0) - 591) <= 20):
        exits = quow_map._exits.get(room_id) or {}
        print(room.get("x"), room.get("y"), name, room_id, exits)

block = """Body Street used to be rather nice.
There are three obvious exits: north, southeast and south."""
print("QUOW", quow_map.locate("", block, "look"))
