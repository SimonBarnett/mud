import daftjunk_minimap
import hunt_loop as h
import quow_map
import _mapgo

DEST = "f4660561831a03b7f6af0793596c1012e749ba20"
text = h.console()
block = daftjunk_minimap.room_block(text)
print("NAMED", quow_map.named_city_map(block))
fix = daftjunk_minimap.locate(text)
print("FIX", fix.get("room_id"), fix.get("name"), fix.get("x"), fix.get("y"))
room = _mapgo.kept_room() or h.latest_room(text)
print("PRINTED", _mapgo.printed_exits(room))
here = fix.get("room_id") or ""
print("CHOICE", _mapgo.hunt_choice(here, DEST, room, "northeast") if here else None)
print("PATH", quow_map.shortest_path(here, DEST) if here else None)
