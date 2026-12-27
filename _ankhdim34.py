import disc_db

steps = disc_db.load_route("Ankh")
print("len", len(steps))
for i in range(374, 386):
    direction, note = steps[i - 1]
    print(f"{i:3} {direction}")
