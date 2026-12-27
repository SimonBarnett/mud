import disc_db
steps = disc_db.load_route("Ankh")
print("len", len(steps))
for i in range(600, min(640, len(steps))):
    direction, note = steps[i]
    note = " ".join((note or "").split())[:110]
    print(f"{i+1:3} {direction:10} {note}")
