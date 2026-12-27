import quow_map

quow_map.load()
for room_id, room in quow_map._rooms.items():
    if room.get("map_id") != 1:
        continue
    name = room.get("name") or ""
    if "corner" in name.lower() and "plaza" in name.lower():
        print(room_id, name, sorted(quow_map._exits.get(room_id, {})))
