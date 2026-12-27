import disc_db

steps = disc_db.load_route("Ankh")
if len(steps) != 655:
    raise SystemExit(f"unexpected length {len(steps)}")
if [d for d, _n in steps[364:368]] != ["northeast", "northeast", "north", "north"]:
    raise SystemExit(f"unexpected steps {[d for d, _n in steps[364:368]]}")
note = "Fast Lane continues to the northeast and southwest"
repaired = steps[:366] + [("northeast", note), ("northeast", note), ("northeast", note)] + steps[366:]
purpose, notes = disc_db.route_meta("Ankh")
disc_db.save_route("Ankh", repaired, purpose, "Ankh", notes)
check = disc_db.load_route("Ankh")
print("steps", len(check))
print("365-374", [d for d, _n in check[364:374]])
print("last", check[-1][0])
