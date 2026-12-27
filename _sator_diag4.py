"""Trace Quow exits with short names and find the post-Sator rejoin."""
import quow_map

quow_map.load()

SHORT = {
    "north": "n",
    "south": "s",
    "east": "e",
    "west": "w",
    "northeast": "ne",
    "northwest": "nw",
    "southeast": "se",
    "southwest": "sw",
}

def info(rid):
    room = quow_map._rooms[rid]
    raw = sorted(quow_map._exits.get(rid, {}))
    return f"{room['map_id']} {room['x']},{room['y']} {room['name'][:72]} | {raw}"

def step(rid, direction):
    key = SHORT.get(direction, direction)
    return quow_map._exits.get(rid, {}).get(key)

def walk(rid, directions):
    print("START", info(rid))
    for direction in directions:
        nxt = step(rid, direction)
        print(f"  {direction} ->", info(nxt) if nxt else "MISSING")
        if not nxt:
            return ""
        rid = nxt
    return rid

# room ids from earlier listing
by_xy = {}
for rid, room in quow_map._rooms.items():
    if room["map_id"] == 1:
        by_xy.setdefault((room["x"], room["y"]), []).append(rid)

def at(x, y, name_part=""):
    hits = by_xy.get((x, y), [])
    if name_part:
        hits = [rid for rid in hits if name_part.lower() in quow_map._rooms[rid]["name"].lower()]
    if len(hits) != 1:
        print("AT", x, y, name_part, "hits", [(h, quow_map._rooms[h]["name"]) for h in hits])
    return hits[0] if hits else ""

water = at(1026, 634, "northern edge")
here = at(1054, 634, "northern edge")
ne = at(1068, 634, "northeastern")
print("=== north from Water Street square room ===")
walk(water, ["north", "north", "northeast", "east", "northeast"])
print("=== north then other exits ===")
n1 = step(water, "north")
if n1:
    print("after north", info(n1))
    for d, nxt in sorted(quow_map._exits.get(n1, {}).items()):
        print(" ", d, info(nxt))

print("=== from current east, northeast ===")
end = walk(here, ["east", "northeast"])
if end:
    print("neighbours:")
    for d, nxt in sorted(quow_map._exits.get(end, {}).items()):
        print(" ", d, info(nxt))

print("=== rooms near 1060-1100, 600-650 ===")
for rid, room in sorted(quow_map._rooms.items(), key=lambda kv: (kv[1]["y"], kv[1]["x"])):
    if room["map_id"] == 1 and 1055 <= room["x"] <= 1120 and 600 <= room["y"] <= 650:
        print(info(rid))

print("=== live links sample ===")
print("apply", quow_map._apply_live_links.__doc__)
