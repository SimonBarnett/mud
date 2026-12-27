import quow_map

quow_map.load()
start = "9b7b4d7b16942b7705137873be8ed97b8cf766fa"
print("START", quow_map._exits[start])
nw = quow_map._exits[start]["nw"]
print("AFTER NW", nw, quow_map._rooms[nw]["name"], quow_map._exits[nw])
sw = quow_map._exits[nw].get("sw")
print("AFTER SW", sw, quow_map._rooms.get(sw), quow_map._exits.get(sw) if sw else None)
dest = "75fe6ee7a6e5f85026ed83cbf5ee99a36a43bf5e"
if sw:
    exits = quow_map._exits[sw]
    short = {"ne": "northeast", "sw": "southwest", "n": "north", "s": "south", "e": "east", "w": "west", "nw": "northwest", "se": "southeast"}
    best = None
    for key, name in short.items():
        nxt = exits.get(key)
        if not nxt:
            continue
        rest = quow_map.shortest_path(nxt, dest)
        print(name, quow_map._rooms[nxt]["name"], None if rest is None else len(rest))
        if rest is None:
            continue
        path = [name] + rest
        if best is None or len(path) < len(best[0]):
            best = (path, name)
    print("BEST", best[0] if best else None)
