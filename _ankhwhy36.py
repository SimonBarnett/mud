import disc_db
import daftjunk_minimap as m

steps = disc_db.load_route("Ankh")
for i, (d, note) in enumerate(steps[341:352], start=342):
    print(f"{i:3} {d:10} {' '.join((note or '').split())[:140]}")

print("walk from 256,298")
x, y = 256, 298
for direction in ("southeast", "southeast", "southeast", "southeast", "east"):
    nxt = m.snap("Ankh-Morpork", x, y, direction, "circle")
    print(direction, None if not nxt else (nxt["x"], nxt["y"], nxt["kind"]))
    if not nxt:
        break
    x, y = nxt["x"], nxt["y"]
