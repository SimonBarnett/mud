import disc_db

steps = disc_db.load_route("Ankh")
for i in range(463, 475):
    print(i, steps[i - 1][0])
