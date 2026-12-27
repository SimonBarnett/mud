import daftjunk_minimap
import hunt_loop as h
import quow_map

text = h.console()
block = h.here_text()
fix = quow_map.locate(text, block, daftjunk_minimap.last_direction)
print("fix", None if not fix else (fix.get("name"), fix.get("room_id"), fix.get("x"), fix.get("y")))
start = (fix or {}).get("room_id") or ""
dest = "66cdb7f0e0fd006c472e00abf2fb23348bb74337"
path = quow_map.shortest_path(start, dest) if start else None
print("path", path)
print("len", None if path is None else len(path))
