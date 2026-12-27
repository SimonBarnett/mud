"""Print Morpork steps around the stop. No commands."""
import disc_db
steps = disc_db.load_route("Morpork")
print("steps", len(steps))
for i in range(566, 576):
    print(i, steps[i - 1][0])
