import hunt_loop as h
from _circhunt import fresh_room
from _hop import fight
from _nw import sentence

SKIP = (
    "mother", "granny", "brerand", "troll", "old woman", "old lady",
    "watch", "priest", "shopkeeper", "sarah", "witch",
)


def show(room: str) -> None:
    print("LOOK", sentence(room), flush=True)
    print("EXITS", " ".join(h.exits_of(room)), flush=True)
    print("WHO", ", ".join(h.living_ids(room)) or "-", flush=True)


def go(step: str) -> str:
    room = fresh_room()
    who = h.living_ids(room)
    low = room.lower()
    if who and not any(word in who[0].lower() for word in SKIP):
        if "potion" not in low:
            fight(room)
            room = fresh_room()
    if step not in h.exits_of(room):
        print(f"HALT {step} not an exit", flush=True)
        show(room)
        raise SystemExit
    chunk = h.send(step)
    if any(bad in chunk.lower() for bad in ("you can't go", "you cannot go", "what?")):
        h.halt(f"blocked {step}")
    print("STEP", step, flush=True)
    return fresh_room()


def arrived(room: str) -> bool:
    low = room.lower()
    return "potion shop" in low or "witches' guild" in low or "hexual" in low


def main() -> None:
    room = fresh_room()
    show(room)
    if "blood alley" in room.lower():
        print("HALT blood alley", flush=True)
        return
    room = go("southwest")
    show(room)
    if "blood alley" in room.lower() and "welcome" not in room.lower():
        print("HALT blood alley", flush=True)
        return
    for step in ("northwest", "west", "west"):
        if arrived(room):
            break
        room = go(step)
        show(room)
    print("HERE", "potion shop" if arrived(room) else "NOT SHOP", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
