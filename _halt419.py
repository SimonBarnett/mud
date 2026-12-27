import disc_db
steps = disc_db.load_route("Morpork")
for n in range(414, 424):
    direction, note = steps[n - 1]
    print(n, direction, (note or "").replace("\n", " ")[:90])
