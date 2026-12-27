import daftjunk_minimap as m
import hunt_loop as h

text = open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read()
print("stamp", m.stamp(text), "fight", h.still_fighting(text))
print(" ".join(m.room_block(text).split())[:400])
print("snap", m.snap("Ankh-Morpork", 144, 323, "southeast", "circle"))
print("near")
for r in sorted(m.rooms("Ankh-Morpork"), key=lambda r: (r["y"], r["x"])):
    if 120 <= r["x"] <= 190 and 290 <= r["y"] <= 370:
        print(r["x"], r["y"], r["kind"], r.get("name"))
