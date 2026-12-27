from pathlib import Path

import area_locations
import hunt_loop

text = hunt_loop.plain(Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace"))
for cmd, room in area_locations.rooms_with_street(text):
    blob = (room.get("text") or "").lower()
    if "holbrook" not in blob:
        continue
    brief = area_locations.norm(room.get("brief") or "")
    exits = area_locations.norm(room.get("exits") or "")
    body = area_locations.norm(room.get("text") or "")
    print("exits", repr(exits))
    print("pigsty in brief", "pigsty hill" in brief)
    print("holbrook in text", "holbrook" in body)
    print("brief tail", brief[-180:])
    break
