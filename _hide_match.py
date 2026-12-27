import quow_map

quow_map.load()
short = {"se": "southeast", "n": "north", "ne": "northeast", "nw": "northwest", "s": "south", "e": "east", "w": "west", "sw": "southwest", "u": "up", "d": "down"}
want = {"southeast", "north", "northeast", "northwest"}
for rid, room in quow_map._rooms.items():
    if room.get("map_id") != 1:
        continue
    exits = quow_map._exits.get(rid) or {}
    names = {short.get(k, k) for k in exits}
    if names == want:
        print(rid, room["x"], room["y"], room.get("name"))

print("--- dragon gate rooms ---")
for rid, room in quow_map._rooms.items():
    name = room.get("name") or ""
    if "Dragon" in name or "Hide Park" in name and room.get("map_id") == 1:
        exits = quow_map._exits.get(rid) or {}
        names = sorted(short.get(k, k) for k in exits)
        if "southeast" in names and "northwest" in names and "north" in names:
            print(rid, room["x"], room["y"], name, names)
