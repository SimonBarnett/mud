import hunt_loop as h
from _circhunt import fresh_room
from _nw import sentence

TO_HATCHETT = (
    "east", "east", "northeast", "east", "northeast", "northeast",
    "east", "east", "east", "west", "west",
    "southwest", "southwest", "southwest",
    "southeast", "south", "southeast", "south", "southeast", "southeast",
    "east", "east", "east", "northeast", "northwest", "southwest",
)


def show(room: str) -> None:
    print("LOOK", sentence(room), flush=True)
    print("EXITS", " ".join(h.exits_of(room)), flush=True)


def go(step: str, room: str | None = None) -> str:
    if room is not None and step in h.DIRS and step not in h.exits_of(room):
        print(f"HALT {step} not an exit", flush=True)
        show(room)
        raise SystemExit
    chunk = h.send(step)
    low = chunk.lower()
    if any(bad in low for bad in ("you can't go", "you cannot go", "what?")):
        h.halt(f"blocked {step}")
    print("STEP", step, flush=True)
    return fresh_room()


def main() -> None:
    dropped = h.plain(h.send("drop bottles", timeout=20)).lower()
    print(dropped, flush=True)
    if "what?" in dropped or "cannot find" in dropped:
        h.send("drop large light lilac bottle")
        h.send("drop large ruby bottle")
        print("DROPPED named", flush=True)
    room = go("backward")
    show(room)
    for step in ("east", "southeast", "northeast"):
        room = go(step, room)
        show(room)
        if "blood alley" in room.lower() and "welcome" not in room.lower():
            print("HALT blood alley", flush=True)
            return
    for _ in range(10):
        low = room.lower()
        if "so crowded" in low and "filigree" in low:
            break
        room = go("east", room)
        show(room)
    else:
        print("HALT no crowded filigree", flush=True)
        return
    for step in TO_HATCHETT:
        room = go(step, room)
        show(room)
        if "hatchett" in room.lower():
            print("HATCHETT", flush=True)
            print("DONE", flush=True)
            return
    room = fresh_room()
    show(room)
    print("HATCHETT" if "hatchett" in room.lower() else "NOT THERE", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
