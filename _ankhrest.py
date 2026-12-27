import disc_db
steps = disc_db.load_route("Ankh")
for i in range(636, len(steps)):
    direction, note = steps[i]
    note = " ".join((note or "").split())[:120]
    print(f"{i+1:3} {direction:10} {note}")
