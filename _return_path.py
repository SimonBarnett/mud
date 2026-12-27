import quow_map

quow_map.load()
start = "a4a00bc993f97216ace642c94f4bf7cb5ced3764"  # middle of New Bridge
dest = "4c74df6f615791a23b9d9bd0d0492005543e857b"
path = [
    "west", "southwest", "south", "southeast", "southeast", "south",
    "southeast", "south", "south", "southwest", "southeast", "south",
    "southeast", "southeast", "southeast", "northeast", "east", "east", "east",
    "southeast", "southeast", "southeast", "northeast", "northeast", "northeast",
    "east", "east", "east", "east",
]
short = {
    "north": "n", "south": "s", "east": "e", "west": "w",
    "northeast": "ne", "northwest": "nw", "southeast": "se", "southwest": "sw",
}
print("SHORTEST", quow_map.shortest_path(start, dest))
rid = start
print("START", quow_map._rooms[rid]["name"])
for i, step in enumerate(path, 1):
    exits = quow_map._exits.get(rid) or {}
    nxt = exits.get(short[step])
    if not nxt:
        print("BREAK", i, step, quow_map._rooms[rid]["name"], exits)
        break
    rid = nxt
    room = quow_map._rooms[rid]
    print(f"{i} {step} -> {room['name']}")
print("END", rid, "OK" if rid == dest else "MISS")
