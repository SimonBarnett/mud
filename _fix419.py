import disc_db

steps = disc_db.load_route("Morpork")
assert steps[417][0] == "east", steps[417]
assert steps[418][0] == "east", steps[418]
assert steps[419][0] == "southwest", steps[419]
note = "Quarry Lane bends southeast, then east, then east into Five Ways"
fixed = steps[:418] + [
    ("southeast", note),
    ("east", note),
    ("east", note),
] + steps[419:]
purpose, notes = disc_db.route_meta("Morpork")
disc_db.save_route("Morpork", fixed, purpose, "Morpork", notes)
check = disc_db.load_route("Morpork")
print("steps", len(check))
for n in range(417, 425):
    print(n, check[n - 1][0])
