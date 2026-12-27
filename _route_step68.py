import disc_db
steps = disc_db.load_route("Morpork")
for i in range(66, 70):
    print(i + 1, steps[i][0])
