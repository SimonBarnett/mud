import disc_db

steps = disc_db.load_route("Ankh")
print("len", len(steps))
for i in range(552, min(len(steps), 620)):
    note = " ".join(steps[i][1].split())
    print(f"{i+1:3} {steps[i][0]:10} {note[:100]}")
