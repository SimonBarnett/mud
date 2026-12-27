"""Named steps, then the one exit that stays on the road. Hunt a lone fair target."""
import hunt_loop as h
from _circhunt import BACK, fresh_room
from _hop import fight
from _nw import blocked, sentence

STEPS = (
    "south", "east", "east", "southeast", "south",
    "southwest", "west", "west", "southwest", "southeast",
)
ORDER = (
    "southeast", "south", "southwest", "east", "west",
    "northeast", "northwest", "north",
)
SKIP = ("mother", "granny", "brerand", "troll", "old woman", "old lady")


def act() -> str:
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
    came = "north"
    for step in STEPS:
        room = act()
        go(step, room)
        came = step
    for _ in range(25):
        room = act()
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
