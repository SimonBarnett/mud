import quow_map

quow_map.load()
start = "9b7b4d7b16942b7705137873be8ed97b8cf766fa"
dest = "75fe6ee7a6e5f85026ed83cbf5ee99a36a43bf5e"
printed = {
    "southeast": "se",
    "north": "n",
    "northeast": "ne",
    "northwest": "nw",
}
exits = quow_map._exits[start]
best = None
for name, key in printed.items():
    nxt = exits.get(key)
    if not nxt:
        print("NO", name)
        continue
    rest = quow_map.shortest_path(nxt, dest)
    print(name, "->", quow_map._rooms[nxt]["name"], "rest", None if rest is None else len(rest))
    if rest is None:
        continue
    path = [name] + rest
    if best is None or len(path) < len(best):
        best = path
print("BEST", None if best is None else len(best))
print(best)
