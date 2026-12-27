import quow_map

quow_map.load()
want = {"north", "northwest", "southeast", "southwest", "northeast", "west", "east", "south"}
for room_id, room in quow_map._rooms.items():
    if room.get("map_id") != 1:
        continue
    name = room.get("name") or ""
    if "plaza of broken moons" not in name:
        continue
    exits = set(quow_map._exits.get(room_id, {}))
    if exits == want or len(exits) >= 7:
        print(room_id, name, sorted(exits))
