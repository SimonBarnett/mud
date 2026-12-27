import disc_db

steps = disc_db.load_route("Ankh")
if len(steps) != 654:
    raise SystemExit(f"unexpected length {len(steps)}")
if steps[355][0] != "east" or steps[356][0] != "east":
    raise SystemExit(f"unexpected steps {steps[355]} {steps[356]}")
# Completed prefix ends at step 356. The unused suffix starts with east,
# which is not a printed exit. Grunefair continues northeast from here.
repaired = steps[:356] + [("northeast", "Grunefair curves east to the northeast and continues to the west")] + steps[356:]
purpose, notes = disc_db.route_meta("Ankh")
disc_db.save_route("Ankh", repaired, purpose, "Ankh", notes)
check = disc_db.load_route("Ankh")
print("steps", len(check))
print("355-360", [d for d, _n in check[354:360]])
print("last", check[-1][0])
