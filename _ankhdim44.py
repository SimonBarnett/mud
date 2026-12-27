import disc_db
import daftjunk_minimap as m
import hunt_loop as h

steps = disc_db.load_route("Ankh")
if steps[420][0] != "east" or steps[421][0] != "north" or steps[422][0] != "southeast":
    raise SystemExit(f"unexpected {[d for d, _n in steps[420:423]]}")
repaired = steps[:421] + steps[422:]
purpose, notes = disc_db.route_meta("Ankh")
disc_db.save_route("Ankh", repaired, purpose, "Ankh", notes)
check = disc_db.load_route("Ankh")
print("steps", len(check))
print("420-424", [d for d, _n in check[419:424]])
print("last", check[-1][0])
fix = m.locate(h.console())
print("locate", fix.get("map"), fix.get("x"), fix.get("y"))
print("exits", h.exits_of(m.room_block(h.console())))
if fix.get("x") is not None:
    print("southeast", m.snap("Ankh-Morpork", int(fix["x"]), int(fix["y"]), "southeast", "circle"))
