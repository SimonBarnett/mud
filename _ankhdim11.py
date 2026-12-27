import disc_db

steps = disc_db.load_route("Ankh")
print("steps", len(steps))
for i in range(354, len(steps)):
    direction, note = steps[i]
    flat = " ".join(note.split())
    print(f"{i+1:3} {direction:10} {flat[:110]}")
