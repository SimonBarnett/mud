import daftjunk_minimap
import quow_map
from pathlib import Path

text = Path(r"C:\mud\play-console.txt").read_bytes().decode("utf-8", "replace")
fix = daftjunk_minimap.locate(text)
print("FIX", {k: fix.get(k) for k in ("map", "x", "y", "name", "room_id", "street")})
quow_map.load()
rid = fix.get("room_id") or ""
print("ROOM", quow_map._rooms.get(rid))
dest = "75fe6ee7a6e5f85026ed83cbf5ee99a36a43bf5e"
print("PATH", quow_map.shortest_path(rid, dest) if rid else None)
print("WILLOWS", quow_map._rooms.get("e2ca43acb5c9a0dbe6894852248f095441b6ee7f"))
print("WILLOWS EXITS", quow_map._exits.get("e2ca43acb5c9a0dbe6894852248f095441b6ee7f"))
