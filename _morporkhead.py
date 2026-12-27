"""Print the first Morpork steps leaving Hatchett."""
import disc_db

steps = disc_db.load_route("Morpork")
for i, (direction, note) in enumerate(steps[:16], 1):
    print(i, direction, " ".join((note or "").split())[:110])
print("--- last ---")
for i, (direction, note) in enumerate(steps[-8:], len(steps) - 7):
    print(i, direction, " ".join((note or "").split())[:110])
