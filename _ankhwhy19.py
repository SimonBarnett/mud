import disc_db
import daftjunk_minimap as m

steps = disc_db.load_route("Ankh")
for i, (d, note) in enumerate(steps[266:285], start=267):
    print(f"{i:3} {d:10} {' '.join((note or '').split())[:130]}")

print("from 648,410")
for direction in ("northeast", "east", "north"):
    print(direction, m.snap("Ankh-Morpork", 648, 410, direction, "circle"))
print("from 662,410 east", m.snap("Ankh-Morpork", 662, 410, "east", "circle"))
print("from 662,410 ne", m.snap("Ankh-Morpork", 662, 410, "northeast", "circle"))
