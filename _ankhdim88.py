import disc_db
steps = disc_db.load_route("Ankh")
for i in range(532, 555):
    direction, note = steps[i]
    print(i + 1, direction, " ".join(note.split())[:110])
