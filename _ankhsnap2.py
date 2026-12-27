import daftjunk_minimap as m

rooms = m.rooms("Ankh-Morpork")
print("near 242,452")
for r in sorted(rooms, key=lambda r: (r["y"], r["x"])):
    if 220 <= r["x"] <= 290 and 430 <= r["y"] <= 470:
        print(r["x"], r["y"], r["kind"], r.get("name"))
print("east", m.snap("Ankh-Morpork", 242, 452, "east"))
text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
print("stamp", m.stamp(text))
print(m.room_block(text)[-400:])
