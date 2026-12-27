import hunt_loop as h
from _circhunt import fresh_room, in_gen_store
from _hop import fight
from _nw import sentence

SKIP = ("mother", "granny", "brerand", "troll", "old woman", "old lady", "watch", "priest", "shopkeeper", "gnoll")


def show(room: str) -> None:
    print("LOOK", sentence(room), flush=True)
    print("EXITS", " ".join(h.exits_of(room)), flush=True)
    print("WHO", ", ".join(h.living_ids(room)) or "-", flush=True)


def go(step: str, room: str) -> str:
    who = h.living_ids(room)
    if who and not any(word in who[0].lower() for word in SKIP):
        fight(room)
        room = fresh_room()
    if step not in h.exits_of(room):
        print(f"HALT {step} not an exit", flush=True)
        print("EXITS", " ".join(h.exits_of(room)), flush=True)
        raise SystemExit
    chunk = h.send(step)
    low = chunk.lower()
    if any(bad in low for bad in ("you can't go", "you cannot go", "what?")):
        h.halt(f"blocked {step}")
    print("STEP", step, flush=True)
    return fresh_room()


def main() -> None:
    room = fresh_room()
    show(room)
    if "peasant" in room.lower() or "assassins" in room.lower():
        room = go("west", room)
        show(room)
    if "south" not in h.exits_of(room):
        print("HALT south not an exit", flush=True)
        return
    room = go("south", room)
    show(room)
    print("INSIDE" if in_gen_store(room) or "counter" in room.lower() else "NOT STORE", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
