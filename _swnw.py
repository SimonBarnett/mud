"""From the Hubwards Gate, northwest to the junction, then sw sw nw."""
import hunt_loop as h
from _circhunt import fresh_room
from _hop import body, fight

STEPS = ("southwest", "southwest", "northwest")


def main() -> None:
    room = fresh_room()
    found = h.exits_of(room)
    if "southwest" not in found and "hubwards gate" in body(room) and "northwest" in found:
        h.send("northwest")
        print("northwest", flush=True)
        room = fresh_room()
    for step in STEPS:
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
    print("HERE", " ".join(h.exits_of(room)), flush=True)


if __name__ == "__main__":
    main()
