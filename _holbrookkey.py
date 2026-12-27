import re
from pathlib import Path

import area_locations
import hunt_loop

text = hunt_loop.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
hits = 0
for cmd, room in area_locations.rooms_with_street(text):
    blob = (room.get("text") or "") + " " + (room.get("brief") or "")
    if "holbrook" not in blob.lower() and "pigsty" not in blob.lower():
        continue
    if "holbrook" not in blob.lower():
        continue
    hits += 1
    if hits <= 6:
        print("street", room.get("street_name"), "exits", room.get("exits"))
        print("brief", " ".join((room.get("brief") or "").split())[:160])
        print("store", area_locations.is_store(room))
        print("key", area_locations.room_key(room)[0], area_locations.room_key(room)[2])
        print("---")
print("holbrook rooms", hits)
