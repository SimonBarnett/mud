import quow_map

quow_map.load()
# street outside Spanky armoury and Tenth Egg armoury
want = set()
for room_id, room in quow_map._rooms.items():
    if room.get("map_id") != 1:
        continue
    if (room["x"], room["y"]) in ((676, 721), (336, 1044)):
        for dest in quow_map._exits.get(room_id, {}).values():
            want.add(dest)
        print("SHOP", room["x"], room["y"], room["name"], room_id[:8])
for room_id in want:
    room = quow_map._rooms[room_id]
    print("NEAR", room["x"], room["y"], room["name"])

print("---CAVE NEIGHBOURS---")
for room_id, room in quow_map._rooms.items():
    if room.get("map_id") == 38 and room.get("x") in range(2060, 2140) and room.get("y") in range(80, 160):
        print(room["x"], room["y"], room["name"])
