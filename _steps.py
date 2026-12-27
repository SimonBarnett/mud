"""s se e e se se s toward Endless. Fight, and save each room."""
import hunt_loop as h
import route_graph
from _circhunt import fresh_room
from _hop import fight
from _zeph import remember

STEPS = ("south", "southeast", "east", "east", "southeast", "southeast", "south")


def main() -> None:
    for step in STEPS:
        room = fresh_room()
        if "obvious exit" not in room.lower():
            h.halt("no room")
        remember(room)
        fight(room)
        found = h.exits_of(room)
        if step not in found:
            print(f"HALT {step} exits={found}", flush=True)
            return
        chunk = h.send(step)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            h.halt(f"blocked {step}")
        print(step, flush=True)
    room = fresh_room()
    remember(room)
    fight(room)
    print("HERE", " ".join(h.exits_of(room)), flush=True)


if __name__ == "__main__":
    main()
