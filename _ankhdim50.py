import daftjunk_minimap as m
import hunt_loop as h

print("rooms")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if 880 <= r["x"] <= 1040 and 430 <= r["y"] <= 560:
        print(r["x"], r["y"], r["kind"], r.get("name"))
print("west from 1026,452", m.snap("Ankh-Morpork", 1026, 452, "west", "circle"))
print("sw from 970,466", m.snap("Ankh-Morpork", 970, 466, "southwest", "circle"))
print("south from 930,508", m.snap("Ankh-Morpork", 930, 508, "south", "circle"))
block = m.room_block(h.console())
print("city", m.city_for(block))
print("exits", h.exits_of(block))
print(" ".join(block.split())[:220])
fix = m.locate(h.console())
print("locate", fix.get("map"), fix.get("x"), fix.get("y"))
