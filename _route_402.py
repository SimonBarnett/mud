"""Print Morpork steps 398-410. No commands."""
import disc_db
steps = disc_db.load_route("Morpork")
for i in range(398, 411):
    print(i, steps[i - 1][0])
