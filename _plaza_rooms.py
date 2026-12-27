import quow_map

quow_map.load()
# inspect one room keys
rooms = quow_map.rooms_on_map(1)
print("count", len(rooms))
# rooms_on_map doesn't include description. Search internal if present.
found = []
for room_id, room in quow_map._rooms.items():
    if room.get("map_id") != 1:
        continue
    blob = " ".join(str(v) for v in room.values()).lower()
    if "wreckage" in blob or "broken moons" in blob or "deep crater" in blob:
        found.append((room_id, room.get("name"), room.get("x"), room.get("y")))
print("plaza-like", len(found))
for item in found:
    print(item)
