"""North out of the Filigree general store, then the saved route to Robert Hatchett."""
import hunt_loop as h

TO_HATCHETT = [
    "east", "east", "northeast", "east", "northeast", "northeast",
    "east", "east", "east", "west", "west",
    "southwest", "southwest", "southwest",
    "southeast", "south", "southeast", "south", "southeast", "southeast",
    "east", "east", "east", "northeast", "northwest", "southwest",
]


def walk(steps: list[str]) -> None:
    for step in steps:
        if h.act_here() == "left":
            h.halt("one exit off the route")
        room = h.latest_room(h.console())
        found = h.exits_of(room)
        if step not in found:
            h.halt(f"missing {step} exits={found}")
        chunk = h.send(step)
        if "can't go" in chunk.lower() or "cannot go" in chunk.lower():
            h.halt(f"blocked {step}")
    h.act_here()
    h.status("at skill trainer")


def main() -> None:
    room = h.latest_room(h.console())
    found = h.exits_of(room)
    if found == ["north"]:
        h.send("north")
    walk(TO_HATCHETT)


if __name__ == "__main__":
    main()
