from collections import deque
import quow_map

quow_map.load()

needles = ("soap", "witch", "potion", "hex", "sarah", "turnwise", "fork", "cheapside", "filigree")
for room_id, room in quow_map._rooms.items():
    if room["map_id"] != 1:
        continue
    name = (room.get("name") or "").lower()
    if any(n in name for n in needles):
        print(room["x"], room["y"], room["name"])
