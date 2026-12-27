import quow_map
quow_map.load()
start = "e2ca43acb5c9a0dbe6894852248f095441b6ee7f"
dest = "75fe6ee7a6e5f85026ed83cbf5ee99a36a43bf5e"
path = quow_map.shortest_path(start, dest)
print(len(path) if path else None)
print(path)
print("FIRST", path[0] if path else None)
print("LAST", path[-1] if path else None)
