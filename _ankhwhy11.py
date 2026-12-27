import daftjunk_minimap as m
import hunt_loop as h

text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
print("stamp", m.stamp(text))
print("fight", h.still_fighting(text))
print(" ".join(m.room_block(text).split())[:400])
rooms = m.rooms("Ankh-Morpork")
print("near 564,382")
for r in sorted(rooms, key=lambda r: (r["y"], r["x"])):
    if 530 <= r["x"] <= 620 and 350 <= r["y"] <= 420:
        print(r["x"], r["y"], r["kind"], r.get("name"))
print("east", m.snap("Ankh-Morpork", 564, 382, "east"))
print("candidates")
for r in rooms:
    dx = r["x"] - 564
    dy = r["y"] - 382
    dist = (dx*dx+dy*dy)**0.5
    if dx > 0 and dist <= 40:
        print(r["x"], r["y"], round(dist,1), r["kind"], r.get("name"))
