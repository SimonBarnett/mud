import daftjunk_minimap as m
import hunt_loop as h

text = h.console()
block = m.room_block(text)
print("city", m.city_for(block))
print("prefer", m.prefer_kind(block))
print("landmark", m.landmark(block))
print("direction", m.last_direction(text))
print("exits", h.exits_of(block))
fix = m.locate(text)
print("locate", fix.get("map"), fix.get("x"), fix.get("y"))
print("snap east 732,32", m.snap("Ankh-Morpork", 732, 32, "east", "circle"))
print("rooms")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if 680 <= r["x"] <= 820 and 0 <= r["y"] <= 80:
        print(r["x"], r["y"], r["kind"], r.get("name"))
