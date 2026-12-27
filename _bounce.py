from pathlib import Path
import daftjunk_minimap
import quow_map

quow_map.load()
text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
fix = daftjunk_minimap.locate(text)
print("HERE", fix.get("room_id"), fix.get("name"), fix.get("x"), fix.get("y"))
dest = "271ca7f16fc1e8eabcb1855adce972e291671c76"
place = quow_map.place_of(dest) or {}
print("DEST", place.get("name"), place.get("x"), place.get("y"), place.get("map"))

# Rooms whose short mentions Tump or gravel path.
hits = []
for room_id, room in quow_map._rooms.items():
    short = (room.get("room_short") or room.get("name") or "")
    low = short.lower()
    if "tump" in low or "gravel" in low:
        hits.append((room.get("map_id"), room.get("xpos"), room.get("ypos"), short, room_id))
print("HITS", len(hits))
for row in sorted(hits, key=lambda r: (r[0] or 0, r[2] or 0, r[1] or 0)):
    exits = quow_map._exits.get(row[4]) or {}
    print(row[1], row[2], row[3], exits)

here = fix.get("room_id") or ""
if here:
    print("PATH", quow_map.shortest_path(here, dest))
    print("EXITS", quow_map._exits.get(here))
