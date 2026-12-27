"""Northwest, then the one exit that is not the way back."""
import re

import hunt_loop as h
from _circhunt import BACK, fresh_room
from _hop import body, fight

ORDER = (
    "northwest", "west", "southwest", "north", "south",
    "northeast", "southeast", "east",
)
BLOCK = ("house", "shop", "store", "pub", "stall", "temple", "alley")


def sentence(room: str) -> str:
    text = body(room)
    for part in text.split("."):
        if any(word in part.lower() for word in ("street", "gate", "junction")):
            return " ".join(part.split())[:220]
    return " ".join(text.split())[:220]


def blocked(room: str, direction: str) -> bool:
    low = body(room).lower()
    for part in re.split(r"[.;]", low):
        if not re.search(rf"\b{direction}\b", part):
            continue
        if any(word in part for word in BLOCK):
            return True
    return False


def main() -> None:
    came = "west"
    forced = "northwest"
    for _ in range(25):
        room = fresh_room()
        if "obvious exit" not in room.lower():
            h.halt("no room")
        low = room.lower()
        if " and " not in low and "sartorn" not in low and not forced:
            fight(room)
            room = fresh_room()
        found = h.exits_of(room)
        back = BACK.get(came, "")
        print("LOOK", sentence(room), flush=True)
        print("EXITS", " ".join(found), "back", back, flush=True)
        if forced and forced in found:
            step = forced
            forced = ""
        else:
            forward = [
                d for d in ORDER
                if d in found and d != back and d not in ("up", "down") and not blocked(room, d)
            ]
            if len(forward) != 1:
                print("BRANCH", " ".join(forward), flush=True)
                return
            step = forward[0]
        chunk = h.send(step)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            h.halt(f"blocked {step}")
        print("STEP", step, flush=True)
        came = step
    print("HALT long", flush=True)


if __name__ == "__main__":
    main()
