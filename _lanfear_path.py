import re
from pathlib import Path
import quow_map
import daftjunk_minimap

quow_map.load()
dest = "a5df4b73f004d57d7ceab81bab38c168736d0c96"
print("DEST", quow_map._rooms.get(dest))
print("DEST EXITS", quow_map._exits.get(dest))

text = Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace")
fix = daftjunk_minimap.locate(text)
print("FIX", {k: fix.get(k) for k in ("map", "x", "y", "name", "room_id")})
start = fix.get("room_id") or ""
if start:
    print("START ROOM", quow_map._rooms.get(start))
    path = quow_map.shortest_path(start, dest)
    print("PATH LEN", None if path is None else len(path))
    print("PATH", path)
