import disc_db

steps = disc_db.load_route("Ankh")
print("len", len(steps))
for i in range(418, 450):
    direction, note = steps[i - 1]
    print(f"{i:3} {direction:10} {' '.join((note or '').split())[:100]}")
