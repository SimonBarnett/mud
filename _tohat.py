"""Walk from the Filigree store to Robert Hatchett without fighting."""
import disc_db
import hunt_loop as h

steps = disc_db.load_route("filigree-store-to-hatchett")
if len(steps) != 20:
    raise SystemExit(f"unexpected route length {len(steps)}")

for index, (direction, note) in enumerate(steps, start=1):
    room = h.latest_room(h.console())
    exits = h.exits_of(room)
    if direction not in exits:
        looked = h.send("look", timeout=20)
        exits = h.exits_of(looked) or h.exits_of(h.latest_room(h.console()))
    if direction not in exits:
        print(f"STOP {index} {direction} not an exit: {exits}")
        raise SystemExit(2)
    reply = h.send(direction, timeout=25)
    low = h.plain(reply).lower()
    if "obvious exit" not in low:
        print(f"STOP {index} {direction} no arrival")
        print(h.plain(reply)[-300:])
        raise SystemExit(2)
    here = h.latest_room(h.console())
    flat = " ".join(h.plain(here).split())
    print(f"{index:2} {direction:10} {flat[:140]}")
    if "robert hatchett" in flat.lower() and "headquarters" in flat.lower():
        print("HATCHETT")
        raise SystemExit(0)

here = " ".join(h.plain(h.latest_room(h.console())).split())
print("END", here[:200])
if "robert hatchett" not in here.lower():
    raise SystemExit(3)
