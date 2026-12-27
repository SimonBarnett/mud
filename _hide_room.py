import quow_map

quow_map.load()
want = {"southeast", "north", "northeast", "northwest"}
short = {"se": "southeast", "n": "north", "ne": "northeast", "nw": "northwest", "s": "south", "e": "east", "w": "west", "sw": "southwest"}
for rid, room in quow_map._rooms.items():
    name = room.get("name") or ""
    if "Hide Park" not in name and "gravel" not in name.lower() and "Dragon Gate" not in name:
        continue
    exits = quow_map._exits.get(rid) or {}
    names = {short.get(k, k) for k in exits}
    print(rid, room["x"], room["y"], name, sorted(names))
