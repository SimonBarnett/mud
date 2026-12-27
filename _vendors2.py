import quow_map
quow_map.load()
for room_id, room in quow_map._rooms.items():
    name = (room.get("name") or "").lower()
    if any(n in name for n in ("ohulan", "brass neck", "oolsk", "wizard", "sator")):
        if room["map_id"] in (1, 38, 46):
            print(room["map_id"], room["x"], room["y"], room["name"])
