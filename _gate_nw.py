import quow_map

quow_map.load()
gate = "66a1864cd24ab66abffde3489f461c8c87afb44c"
print("GATE", quow_map._rooms[gate]["name"], quow_map._exits.get(gate))
nw = (quow_map._exits.get(gate) or {}).get("nw")
print("NW", nw, quow_map._rooms.get(nw))
print("NW EXITS", quow_map._exits.get(nw) if nw else None)
dest = "75fe6ee7a6e5f85026ed83cbf5ee99a36a43bf5e"
if nw:
    path = quow_map.shortest_path(nw, dest)
    print("PATH", None if path is None else len(path))
    print(path)
