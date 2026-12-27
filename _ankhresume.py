import disc_db
import hunt_loop as h

steps = disc_db.load_route("Ankh")
if len(steps) != 655:
    raise SystemExit(f"unexpected length {len(steps)}")
if steps[341][0] != "southeast" or steps[342][0] != "southeast" or steps[343][0] != "east":
    raise SystemExit(f"unexpected steps {steps[341][0]} {steps[342][0]} {steps[343][0]}")
text = h.plain(h.console_tail())
if "one large house takes up the majority of this part of dimwell" not in text.lower():
    raise SystemExit("not in the Dimwell room")
if "northwest and east" not in text.lower():
    raise SystemExit("Dimwell exits changed")
fixed = steps[:342] + steps[343:]
purpose, notes = disc_db.route_meta("Ankh")
disc_db.save_route("Ankh", fixed, purpose, "Ankh", notes)
check = disc_db.load_route("Ankh")
print("SAVED", len(check))
for i in range(340, 346):
    print(i + 1, check[i][0], " ".join(check[i][1].split())[:70])
print("LAST", check[-1][0])
