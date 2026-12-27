import disc_db
steps = disc_db.load_route("Morpork")
for i in range(37, 75):
    d, note = steps[i - 1]
    print(f"{i} {d} | {note[:90]}")
