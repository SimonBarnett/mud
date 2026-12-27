"""Check placement and path from Jonas's office. No commands."""
import hunt_loop as h
import daftjunk_minimap
import quow_map

text = h.console()
block = daftjunk_minimap.room_block(text)
print("block", bool(block), "exits" if "obvious exit" in block.lower() else "no exits")
fix = daftjunk_minimap.locate(text)
print("fix", fix.get("name"), fix.get("room_id"), fix.get("x"), fix.get("y"))
dest = "2ff7c7005152e05724c9014132e3059c8b60169c"
start = fix.get("room_id") or ""
print("path", quow_map.shortest_path(start, dest) if start else None)
