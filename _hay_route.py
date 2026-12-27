import daftjunk_minimap
import hunt_loop as h
import quow_map

text = h.console()
block = h.here_text()
fix = quow_map.locate(text, block, daftjunk_minimap.last_direction)
print("fix", fix)
start = (fix or {}).get("room_id") or ""
dest = "271ca7f16fc1e8eabcb1855adce972e291671c76"
path = quow_map.shortest_path(start, dest) if start else None
print("start", start)
print("path", path)
print("len", None if path is None else len(path))
