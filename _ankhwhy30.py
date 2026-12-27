import disc_db
import daftjunk_minimap as m
import hunt_loop as h

steps = disc_db.load_route("Ankh")
for i, (d, note) in enumerate(steps[314:325], start=315):
    print(f"{i:3} {d:10} {' '.join((note or '').split())[:140]}")
text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
print("STAMP", m.stamp(text))
print("FIGHT", h.still_fighting(text))
print(" ".join(m.room_block(text).split())[:500])
print("near")
for r in m.rooms("Ankh-Morpork"):
    if 200 <= r["x"] <= 250 and 130 <= r["y"] <= 180:
        print(r["x"], r["y"], r["kind"], r.get("name"))
