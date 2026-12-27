"""From Sartorn's shop to Brerand's retail on Tenth Egg. No fights."""
import hunt_loop as h

# Reverse of the walk that entered the shop, then west onto Tenth Egg.
FIRST = ("west", "west", "west", "north", "northeast", "northeast", "north", "west")
# Saved street from east of the curve to the nose stall. Do not enter the clothes shop.
THEN = ("west", "northwest", "northwest", "west", "northwest", "northwest", "northwest")


def go(step: str) -> str:
    found = h.exits_of(h.latest_room(h.console()))
    if step not in found:
        h.halt(f"missing {step} exits={found}")
    room = h.send(step, timeout=25)
    text = " ".join(h.plain(room).split())
    print(step, text[:180])
    if "what?" in room.lower() or "can't go" in room.lower():
        h.halt(f"blocked {step}")
    return room


def main() -> None:
    room = h.send("look", timeout=20)
    low = room.lower()
    if "scabbard" not in low and "sartorn" not in low:
        h.halt("not at sartorn")
    for step in FIRST:
        room = go(step)
    low = h.plain(room).lower()
    if "tenth egg" not in low and "east of the curve" not in low:
        h.halt("not on tenth egg yet")
    for step in THEN:
        room = go(step)
        low = h.plain(room).lower()
        if "at the armoury" in low or "brerand" in low:
            break
    low = h.plain(room).lower()
    found = h.exits_of(room)
    if "armoury retail" in low or "brerand" in low:
        print("ARRIVED")
        return
    if "narrow stall" in low and "northwest" in found:
        room = go("northwest")
        found = h.exits_of(room)
    if "northeast" in found and ("armoury" in h.plain(room).lower() or "tenth egg" in h.plain(room).lower()):
        room = go("northeast")
    if "armoury" not in h.plain(room).lower() and "brerand" not in h.plain(room).lower():
        h.halt("not at the armoury")
    print("ARRIVED")


if __name__ == "__main__":
    main()
