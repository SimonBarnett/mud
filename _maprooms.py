import sqlite3
from pathlib import Path

import quow_map

quow_map.load() if hasattr(quow_map, "load") else None
# rooms dict
rooms = getattr(quow_map, "_rooms", {})
print("rooms", len(rooms))
for room_id, room in rooms.items():
    if room.get("map_id") == 10 and abs(int(room.get("x", -999)) - 916) <= 2 and abs(int(room.get("y", -999)) - 78) <= 2:
        print("temples", room_id, room)
    if room.get("map_id") != 10 and abs(int(room.get("x", -999)) - 886) <= 2 and abs(int(room.get("y", -999)) - 928) <= 2:
        print("city", room_id, room.get("map_id"), room.get("x"), room.get("y"), room.get("short"), room.get("kind"))

# also search short names
for room_id, room in rooms.items():
    short = (room.get("short") or "").lower()
    if "small gods" in short and ("shop" in short or "priest" in short or "ordinary" in short):
        print("name", room.get("map_id"), room.get("x"), room.get("y"), room.get("short"))
