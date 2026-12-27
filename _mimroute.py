import disc_db

steps = disc_db.load_route("turnwise-maul")
print("STEPS", len(steps))
print("LAST", steps[-1] if steps else "")
