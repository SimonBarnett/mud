"""Debug placement of Jonas's office. No commands."""
import hunt_loop as h
import quow_map
import daftjunk_minimap

text = h.console()
block = daftjunk_minimap.room_block(text)
print("BLOCK START")
print(h.plain(block)[:800] if block else "NO BLOCK")
print("BLOCK END")
quow_map.load()
placed = quow_map.locate(text, block, "northeast")
print("placed", placed)
# try seed and city place
plain = h.plain(block)
print("seed", quow_map.seed(plain))
print("printed", sorted(quow_map.printed_exits(plain)))
# find jonas rooms
for rid, room in quow_map._rooms.items():
    name = (room.get("name") or "").lower()
    if "jonas" in name or "opulent" in name or "ridings" in name:
        print(room["map_id"], room["x"], room["y"], room["name"], sorted(quow_map._exits.get(rid, {})), rid)
