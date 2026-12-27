"""First leg: Hatchett to the street outside the leather tent. No fights."""
import disc_db
import hunt_loop as h

ROUTE = "hq-waypoint-circuit"
# Walked before: gate, Upper Broadway, Turnwise, the Maul, southwest side, then north.
STEPS = (
    "northeast", "southeast",
    "northeast", "northeast", "north", "northwest", "north",
    "northeast", "northeast", "north", "east", "north",
)


def room() -> str:
    return h.plain(h.latest_room(h.console()))


def save(steps):
    disc_db.save_route(
        ROUTE,
        steps,
        "Waypoint street route, built one walked step at a time.",
        "waypoint street circuit",
        "Start at Hatchett. Leather shop is the street on the west side of the Plaza. Do not enter the tent.",
    )


def main() -> None:
    h.send("look")
    text = room().lower()
    if "obvious exit" not in text:
        print("FAULT no room")
        return
    if "headquarters" not in text and "palace guard" not in text:
        print("FAULT not at Hatchett")
        print(text[:240])
        return
    done = []
    for step in STEPS:
        found = h.exits_of(room())
        if step not in found:
            print(f"FAULT missing {step} exits={found}")
            save(done)
            return
        chunk = h.send(step)
        low = chunk.lower()
        if any(bad in low for bad in ("you can't go", "you cannot go", "what?", "there is no exit", "alas, you cannot", "that doesn't work")):
            print(f"FAULT blocked {step}")
            save(done)
            return
        done.append((step, " ".join(room().split())[:180]))
        save(done)
        here = room().lower()
        print(f"{len(done)} {step}", flush=True)
        if "leatherworking tent" in here:
            print("FAULT entered the leather tent")
            return
        if "west side of the plaza of broken moons" in here:
            print("HIT leather shop")
            return
    print("FAULT leather shop not reached")
    print(room()[:240])


if __name__ == "__main__":
    main()
