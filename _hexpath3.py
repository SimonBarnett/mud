import quow_map

quow_map.load()

print("---ALL POTION/WITCH/HEX---")
for room_id, room in quow_map._rooms.items():
    name = (room.get("name") or "").lower()
    if any(word in name for word in ("potion", "witch", "hexual", "healing")):
        print(room["map_id"], room["x"], room["y"], room["name"])

print("---NEIGHBOURS OF 609,802---")
for room_id, room in quow_map._rooms.items():
    if room["map_id"] == 1 and room["x"] == 609 and room["y"] == 802:
        print(room)
        for direction, dest in quow_map._exits.get(room_id, {}).items():
            other = quow_map._rooms.get(dest, {})
            print(" ", direction, other.get("map_id"), other.get("x"), other.get("y"), other.get("name"))

print("---WELCOME SOAP ROOMS---")
for room_id, room in quow_map._rooms.items():
    name = (room.get("name") or "").lower()
    if "welcome soap" in name or "soap" in name:
        print(room["map_id"], room["x"], room["y"], room["name"])
        for direction, dest in quow_map._exits.get(room_id, {}).items():
            other = quow_map._rooms.get(dest, {})
            print("   ", direction, other.get("map_id"), other.get("x"), other.get("y"), other.get("name"))
