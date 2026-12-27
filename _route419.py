import disc_db
steps = disc_db.load_route("Morpork")
for n in range(400, 440):
    direction, note = steps[n - 1]
    print(f"{n:3d} {direction:10s} {(note or '').replace(chr(10), ' ')[:100]}")
