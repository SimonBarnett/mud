import disc_db

steps = disc_db.load_route("Morpork")
print("steps", len(steps))
for i in range(54, 62):
    direction, note = steps[i]
    print(i + 1, direction, "|", (note or "").replace("\n", " ")[:160])
