import quow_map

quow_map.load()
for room_id, room in quow_map._rooms.items():
    if room.get("map_id") != 1:
        continue
    if room.get("x") == 840 and room.get("y") == 204:
        print("JONAS", room_id, room.get("name"), sorted(quow_map._exits.get(room_id, {})))
        for direction, dest in quow_map._exits.get(room_id, {}).items():
            print(" ", direction, dest, quow_map._rooms.get(dest, {}).get("name"))
