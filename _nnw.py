"""n, nw, w, nw, then the one exit that is not the way back."""
import hunt_loop as h
from _circhunt import BACK, fresh_room
from _hop import fight
from _nw import blocked, sentence

STEPS = ("north", "northwest", "west", "northwest")
ORDER = (
    "northwest", "west", "north", "southwest", "northeast",
    "south", "east", "southeast",
)


def act(room: str) -> str:
    who = h.living_ids(room)
    print("LOOK", sentence(room), flush=True)
    print("EXITS", " ".join(h.exits_of(room)), flush=True)
    print("WHO", ", ".join(who) if who else "-", flush=True)
    if who and not any(word in who[0].lower() for word in ("mother", "granny", "brerand")):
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
    room = fresh_room()
    came = "north"
    for step in STEPS:
        room = act(room if "obvious exit" in room.lower() else fresh_room())
        go(step, room)
        came = step
        room = ""
    for _ in range(25):
        room = act(fresh_room())
        back = BACK.get(came, "")
        forward = [
            d for d in ORDER
            if d in h.exits_of(room) and d != back and d not in ("up", "down") and not blocked(room, d)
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
