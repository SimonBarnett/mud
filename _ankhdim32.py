import daftjunk_minimap as m
import hunt_loop as h

text = h.console()
block = m.room_block(text)
print("city", m.city_for(block))
print("prefer", m.prefer_kind(block))
print("landmark", m.landmark(block))
print("direction", m.last_direction(text))
print("exits", h.exits_of(block))
print("endless", "endless street" in block.lower())
fix = m.locate(text)
print("locate", fix.get("map"), fix.get("x"), fix.get("y"))
print("snap north from 550,32", m.snap("Ankh-Morpork", 550, 32, "north", "circle"))
print("rooms")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if 500 <= r["x"] <= 620 and 0 <= r["y"] <= 80:
        print(r["x"], r["y"], r["kind"], r.get("name"))
