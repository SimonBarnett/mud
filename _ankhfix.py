"""Insert the remaining Endless Street steps before the docks.

Steps 1-123 stay as walked. The saved east step onto the docks is kept,
after the south and southwest rooms the saved directions skipped.
"""
import disc_db

steps = disc_db.load_route("Ankh")
if len(steps) != 651:
    raise SystemExit(f"unexpected length {len(steps)}")
if steps[123][0] != "east":
    raise SystemExit(f"step 124 is {steps[123][0]}")

insert = [
    ("south", "Endless Street continuing south"),
    ("south", "Endless Street curving southwest"),
    ("southwest", "Endless Street continuing south"),
    ("south", "Endless Street at the Ankh river"),
]
fixed = steps[:123] + insert + steps[123:]
purpose, notes = disc_db.route_meta("Ankh")
disc_db.save_route("Ankh", fixed, purpose, "Ankh", notes)
check = disc_db.load_route("Ankh")
print("SAVED", len(check))
for i in range(122, 130):
    print(i + 1, check[i][0], check[i][1][:64])
print("LAST", check[-1][0])
