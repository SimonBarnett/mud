"""Return to the Kicklebury and Tenth Egg junction on the restored Morpork route.

The reverse street path is fixed. Each step must be a printed exit.
Shops, the Limping Gate, and houses are not entered. No fighting.
Arrival is the Tenth Egg t-junction, completed route step 353.
"""
import hunt_loop as h

# From the violin room west of the brickmaking heart, back to the junction.
PATH = [
    "east",
    "southeast",
    "east",
    "east",
    "southeast",
    "north",
    "northeast",
    "northeast",
    "north",
]


def room_now() -> str:
    room = h.latest_room(h.console())
    if "obvious exit" not in h.plain(room).lower():
        h.send("look")
        room = h.latest_room(h.console())
    return room


def flat(room: str) -> str:
    return " ".join(h.plain(room).lower().split())


def main() -> None:
    room = room_now()
    print("START", h.exits_of(room), flat(room)[:160], flush=True)
    for step in PATH:
        exits = h.exits_of(room)
        if step not in exits:
            print("HALT", step, "not in", exits, flat(room)[:160], flush=True)
            raise SystemExit(2)
        low = flat(room)
        if step == "east" and "scabbard shop is open" in low:
            print("HALT east would enter the scabbard shop", flush=True)
            raise SystemExit(2)
        if step == "southwest" and "limping gate" in low:
            print("HALT southwest would enter the Limping Gate", flush=True)
            raise SystemExit(2)
        h.send(step)
        room = room_now()
        print(step, "->", h.exits_of(room), flat(room)[:160], flush=True)
        low = flat(room)
        if "newest scabbard shop" in low or "limping gate stands" in low and "southwest" not in h.exits_of(room):
            print("HALT left the street", flush=True)
            raise SystemExit(2)

    low = flat(room)
    exits = h.exits_of(room)
    if "tenth egg street t-junctions" not in low or "west" not in exits:
        print("HALT not at the Tenth Egg junction", exits, low[:180], flush=True)
        raise SystemExit(2)
    print("ONROUTE 353", flush=True)


if __name__ == "__main__":
    main()
