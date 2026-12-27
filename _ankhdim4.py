import disc_db

steps = disc_db.load_route("Ankh")
for i in range(330, min(370, len(steps))):
    direction, note = steps[i]
    print(f"{i+1:3} {direction:10} {note}")
