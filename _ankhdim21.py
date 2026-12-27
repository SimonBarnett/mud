import daftjunk_minimap as m
import hunt_loop as h

print("rooms")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if 350 <= r["x"] <= 460 and 190 <= r["y"] <= 270:
        print(r["x"], r["y"], r["kind"], r.get("name"))
print("snap east from 382,228", m.snap("Ankh-Morpork", 382, 228, "east", "circle"))
print("snap east any", m.snap("Ankh-Morpork", 382, 228, "east", ""))
for direction in ("east", "west", "northeast", "southeast", "north", "south"):
    hit = m.snap("Ankh-Morpork", 382, 228, direction, "circle")
    print(direction, None if not hit else (hit["x"], hit["y"], hit["kind"]))
block = m.room_block(h.console())
print("prefer", m.prefer_kind(block))
print("landmark", m.landmark(block))
fix = m.locate(h.console())
print("locate", fix.get("map"), fix.get("x"), fix.get("y"))
print("exits", h.exits_of(block))
