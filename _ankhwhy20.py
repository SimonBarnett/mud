import daftjunk_minimap as m
import hunt_loop as h

text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
block = m.room_block(text)
print(" ".join(block.split())[:500])
print("stamp", m.stamp(text))
print("kind", m.prefer_kind(block), "dir", m.last_direction(text))
print("snap", m.snap("Ankh-Morpork", 718, 312, "northwest", m.prefer_kind(block)))
print("fight", h.still_fighting(text))
print("near")
for r in m.rooms("Ankh-Morpork"):
    dx = r["x"] - 718
    dy = r["y"] - 312
    dist = (dx*dx+dy*dy)**0.5
    if dx < 0 and dy < 0 and dist <= 40:
        print(r["x"], r["y"], round(dist,1), r["kind"], r.get("name"))
