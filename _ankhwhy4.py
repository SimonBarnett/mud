import disc_db
import daftjunk_minimap as m

steps = disc_db.load_route("Ankh")
for i, (d, note) in enumerate(steps[249:270], start=250):
    print(f"{i:3} {d:10} {' '.join((note or '').split())[:140]}")

rooms = m.rooms("Ankh-Morpork")
print("near 410,438")
for r in sorted(rooms, key=lambda r: (r["y"], r["x"])):
    if 380 <= r["x"] <= 460 and 400 <= r["y"] <= 470:
        print(r["x"], r["y"], r["kind"], r.get("name"))
print("ne from 410,438", m.snap("Ankh-Morpork", 410, 438, "northeast"))
