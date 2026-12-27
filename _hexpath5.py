import quow_map

quow_map.load()
for room_id, room in quow_map._rooms.items():
    if room["map_id"] == 1 and room["x"] == 662 and room["y"] == 802:
        print(room["name"])
        for direction, dest in quow_map._exits.get(room_id, {}).items():
            other = quow_map._rooms.get(dest, {})
            print(direction, other.get("x"), other.get("y"), other.get("name"))
