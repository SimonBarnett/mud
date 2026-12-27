import re
from pathlib import Path
import quow_map

plain = re.sub(r"\x1b\[[0-9;]*m", "", Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace"))
plain = plain.replace("39;49m", "")
idx = plain.rfind(">> 'southwest'")
chunk = plain[idx:idx+900]
print(chunk)
quow_map.load()
short = {"ne": "northeast", "sw": "southwest", "n": "north", "s": "south", "e": "east", "w": "west", "nw": "northwest", "se": "southeast"}
print("--- soake with east ---")
for rid, room in quow_map._rooms.items():
    name = room.get("name") or ""
    if "Soake" not in name or room.get("map_id") != 1:
        continue
    exits = quow_map._exits.get(rid) or {}
    names = sorted(short.get(k, k) for k in exits)
    if "east" in names or "west" in names:
        print(rid, room["x"], room["y"], name, names)
