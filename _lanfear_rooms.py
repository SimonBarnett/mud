import quow_map

quow_map.load()
start = "4c74df6f615791a23b9d9bd0d0492005543e857b"
path = ['west', 'west', 'west', 'west', 'southwest', 'southwest', 'southwest', 'northwest', 'northwest', 'northwest', 'west', 'west', 'west', 'southwest', 'northwest', 'northwest', 'northwest', 'north', 'northwest', 'northeast', 'north', 'north', 'northwest', 'north', 'northwest', 'northwest', 'north', 'northeast', 'east', 'south']
short = {
    "north": "n", "south": "s", "east": "e", "west": "w",
    "northeast": "ne", "northwest": "nw", "southeast": "se", "southwest": "sw",
}
rid = start
print("START", quow_map._rooms[rid]["name"])
for i, step in enumerate(path, 1):
    exits = quow_map._exits.get(rid) or {}
    nxt = exits.get(short[step])
    if not nxt:
        print("BREAK", i, step, "from", rid, exits)
        break
    rid = nxt
    room = quow_map._rooms[rid]
    print(f"{i} {step} -> {room['name']} map={room['map_id']} {room.get('kind')}")
print("END", rid)
