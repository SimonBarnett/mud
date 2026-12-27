"""Print Morpork steps around the Five Ways fault."""
import disc_db

steps = disc_db.load_route("Morpork")
print("LEN", len(steps))
for index in range(410, 440):
    if index < len(steps):
        print(index + 1, steps[index])
