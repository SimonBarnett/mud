import daftjunk_minimap as m
import hunt_loop as h

block = m.room_block(h.console())
print("landmark", m.landmark(block))
print("phrase", "slightly muddy path leading along the lakeside" in " ".join(block.lower().split()))
print("exits", h.exits_of(block))
print(" ".join(block.split())[:260])
print("snap north", m.snap("Ankh-Morpork", 1054, 256, "north", "circle"))
print("rooms")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if 1000 <= r["x"] <= 1120 and 200 <= r["y"] <= 280:
        print(r["x"], r["y"], r["kind"], r.get("name"))
