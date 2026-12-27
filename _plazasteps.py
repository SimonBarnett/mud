"""Print Morpork steps around the Plaza of Broken Moons."""
import disc_db

steps = disc_db.load_route("Morpork")
for i, (direction, note) in enumerate(steps, 1):
    blob = " ".join((note or "").split()).lower()
    if "plaza" in blob or "small gods" in blob or "barbican" in blob or "maul" in blob:
        print(i, direction, " ".join((note or "").split())[:120])
