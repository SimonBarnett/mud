import daftjunk_minimap as m
import hunt_loop as h

print("snap south", m.snap("Ankh-Morpork", 1096, 438, "south", "circle"))
print("rooms")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if 1040 <= r["x"] <= 1160 and 400 <= r["y"] <= 500:
        print(r["x"], r["y"], r["kind"], r.get("name"))
block = m.room_block(h.console())
print("city", m.city_for(block))
print("exits", h.exits_of(block))
print("locate", m.locate(h.console()).get("x"), m.locate(h.console()).get("y"))
