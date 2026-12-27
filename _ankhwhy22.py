import daftjunk_minimap as m
import hunt_loop as h
import disc_db

text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
block = m.room_block(text)
print(" ".join(block.split())[:450])
print("stamp", m.stamp(text), "fight", h.still_fighting(text))
print("snap", m.snap("Ankh-Morpork", 732, 158, "northwest", m.prefer_kind(block)))
steps = disc_db.load_route("Ankh")
for i, (d, note) in enumerate(steps[277:290], start=278):
    print(f"{i:3} {d:10} {' '.join((note or '').split())[:120]}")
print("near")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if 680 <= r["x"] <= 770 and 120 <= r["y"] <= 180:
        print(r["x"], r["y"], r["kind"], r.get("name"))
