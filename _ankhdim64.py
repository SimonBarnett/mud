import disc_db
steps = disc_db.load_route("Ankh")
print("len", len(steps))
for i in range(485, min(len(steps), 520)):
    direction, note = steps[i]
    print(i + 1, direction, " ".join(note.split())[:90])
