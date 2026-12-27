import hunt_loop as h
from _circhunt import fresh_room
from _hop import fight
from _nw import sentence

STEPS = ("south", "south", "west", "west", "west", "north")
SKIP = ("mother", "granny", "brerand", "troll", "old woman", "old lady", "watch", "priest")


def blocked(chunk: str) -> bool:
    low = chunk.lower()
    return any(
        bad in low
        for bad in (
            "you can't go",
            "you cannot go",
            "what?",
            "there is no exit",
            "alas, you cannot",
        )
    )


def main() -> None:
    for step in STEPS:
        room = fresh_room()
        if "obvious exit" not in room.lower():
            h.halt("no room")
        who = h.living_ids(room)
        print("LOOK", sentence(room), flush=True)
        print("EXITS", " ".join(h.exits_of(room)), flush=True)
        print("WHO", ", ".join(who) if who else "-", flush=True)
        if who and not any(word in who[0].lower() for word in SKIP):
            fight(room)
            room = fresh_room()
        if step not in h.exits_of(room):
            print(f"HALT {step} not an exit", flush=True)
            print("EXITS", " ".join(h.exits_of(room)), flush=True)
            return
        chunk = h.send(step)
        if blocked(chunk):
            h.halt(f"blocked {step}")
        print("STEP", step, flush=True)
    room = fresh_room()
    print("HERE", sentence(room), flush=True)
    print("EXITS", " ".join(h.exits_of(room)), flush=True)
    print("WHO", ", ".join(h.living_ids(room)) or "-", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
