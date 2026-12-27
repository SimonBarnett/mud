"""e, ne, n. Send a step only when it is a printed exit. Fight a lone fair target."""
import hunt_loop as h
from _circhunt import fresh_room
from _hop import fight
from _nw import sentence

STEPS = ("east", "northeast", "north")


def main() -> None:
    for step in STEPS:
        room = fresh_room()
        if "obvious exit" not in room.lower():
            h.halt("no room")
        who = h.living_ids(room)
        print("LOOK", sentence(room), flush=True)
        print("EXITS", " ".join(h.exits_of(room)), flush=True)
        print("WHO", ", ".join(who) if who else "-", flush=True)
        if who and "mother" not in who[0].lower():
            fight(room)
            room = fresh_room()
        found = h.exits_of(room)
        if step not in found:
            print(f"HALT {step} not an exit", flush=True)
            return
        chunk = h.send(step)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            h.halt(f"blocked {step}")
        print("STEP", step, flush=True)
    room = fresh_room()
    print("HERE", sentence(room), flush=True)
    print("EXITS", " ".join(h.exits_of(room)), flush=True)
    print("WHO", ", ".join(h.living_ids(room)) or "-", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
