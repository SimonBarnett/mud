import hunt_loop as h
from _circhunt import fresh_room, store_exit, in_gen_store
from _hop import fight
from _nw import sentence

SKIP = ("mother", "granny", "brerand", "troll", "old woman", "old lady", "watch", "priest", "shopkeeper")


def show(room: str) -> None:
    print("LOOK", sentence(room), flush=True)
    print("EXITS", " ".join(h.exits_of(room)), flush=True)
    print("WHO", ", ".join(h.living_ids(room)) or "-", flush=True)


def go(step: str) -> None:
    chunk = h.send(step)
    low = chunk.lower()
    if any(bad in low for bad in ("you can't go", "you cannot go", "what?")):
        h.halt(f"blocked {step}")
    print("STEP", step, flush=True)


def main() -> None:
    room = fresh_room()
    show(room)
    if in_gen_store(room):
        print("HERE inside", flush=True)
        print("DONE", flush=True)
        return
    # North of the Cheapside junction. South, then east along Filigree.
    if "cheapside with filigree" in room.lower() and "south" in h.exits_of(room):
        go("south")
        room = fresh_room()
        show(room)
    for _ in range(12):
        door = store_exit(room)
        if door:
            who = h.living_ids(room)
            if who and not any(word in who[0].lower() for word in SKIP):
                fight(room)
                room = fresh_room()
                door = store_exit(room) or door
            if door not in h.exits_of(room):
                print(f"HALT {door} not an exit", flush=True)
                return
            go(door)
            room = fresh_room()
            show(room)
            print("INSIDE" if in_gen_store(room) else "NOT STORE", flush=True)
            print("DONE", flush=True)
            return
        if "east" not in h.exits_of(room):
            print("HALT east not an exit", flush=True)
            print("EXITS", " ".join(h.exits_of(room)), flush=True)
            return
        who = h.living_ids(room)
        if who and not any(word in who[0].lower() for word in SKIP):
            fight(room)
            room = fresh_room()
        go("east")
        room = fresh_room()
        show(room)
    print("HALT no store", flush=True)


if __name__ == "__main__":
    main()
