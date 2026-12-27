"""Southwest, southeast, then the one exit that is not the way back."""
import hunt_loop as h
from _circhunt import BACK, fresh_room
from _hop import fight
from _nw import blocked, sentence

ORDER = (
    "southeast", "south", "southwest", "east", "west",
    "northeast", "northwest", "north",
)


def act(room: str) -> str:
    who = h.living_ids(room)
    print("LOOK", sentence(room), flush=True)
    print("EXITS", " ".join(h.exits_of(room)), flush=True)
    print("WHO", ", ".join(who) if who else "-", flush=True)
    if who and "mother" not in who[0].lower() and "brerand" not in who[0].lower():
        fight(room)
        room = fresh_room()
    return room


def go(step: str, room: str) -> None:
    if step not in h.exits_of(room):
        print(f"HALT {step} not an exit", flush=True)
        raise SystemExit(0)
    chunk = h.send(step)
    if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
        h.halt(f"blocked {step}")
    print("STEP", step, flush=True)


def main() -> None:
    room = act(fresh_room())
    go("southwest", room)
    room = act(fresh_room())
    go("southeast", room)
    came = "southeast"
    for _ in range(30):
        room = act(fresh_room())
        found = h.exits_of(room)
        back = BACK.get(came, "")
        forward = [
            d for d in ORDER
            if d in found and d != back and d not in ("up", "down") and not blocked(room, d)
        ]
        if len(forward) != 1:
            print("BRANCH", " ".join(forward), "back", back, flush=True)
            return
        step = forward[0]
        go(step, room)
        came = step
    print("HALT long", flush=True)


if __name__ == "__main__":
    main()
