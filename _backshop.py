"""n, nw, nw, s back into the Zephire shop. Stop there."""
import hunt_loop as h
from _circhunt import fresh_room

STEPS = ("north", "northwest", "northwest", "south")


def main() -> None:
    for step in STEPS:
        room = fresh_room()
        found = h.exits_of(room)
        if step not in found:
            print(f"HALT {step} exits={found}", flush=True)
            return
        chunk = h.send(step)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            h.halt(f"blocked {step}")
        print(step, flush=True)
    print("HERE", " ".join(h.exits_of(fresh_room())), flush=True)


if __name__ == "__main__":
    main()
