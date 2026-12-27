import disc_db

steps = disc_db.load_route("Ankh")
for i in range(470, 490):
    print(i, steps[i - 1][0])
