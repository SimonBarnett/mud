import quow_map

quow_map.load()
for room_id, room in quow_map._rooms.items():
    if room.get("map_id") != 1:
        continue
    name = room.get("name") or ""
    if "plaza of broken moons" not in name.lower():
        continue
    exits = sorted(quow_map._exits.get(room_id, {}))
    print(len(exits), name, exits, room_id)
