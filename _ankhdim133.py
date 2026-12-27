import disc_db

steps = disc_db.load_route("Ankh")
for i in range(490, 555):
    note = " ".join(steps[i][1].split())
    print(f"{i+1:3} {steps[i][0]:10} {note[:90]}")
