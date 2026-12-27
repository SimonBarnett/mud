"""Print saved Morpork steps around the last halt."""
import disc_db

steps = disc_db.load_route("Morpork")
print("count", len(steps))
for number in range(560, 580):
    direction, note = steps[number - 1]
    note = " ".join((note or "").split())
    print(f"{number} {direction} {note[:140]}")
