"""Follow Endless Street to the Onion Gate. Do not take Lobbin Clout north."""
import hunt_loop as h
from _circhunt import BACK, fresh_room
from _dethunt import off_street
from _hop import body, fight
from _endless import on_street
from _zeph import remember

STAGE = "endless"


def pick(room: str, came: str) -> str:
    global STAGE
    found = h.exits_of(room)
    low = body(room)
    back = BACK.get(came, "")
    for word in ("gate", "onion"):
        for direction in ("southwest", "southeast", "west", "south", "northeast", "east", "northwest", "north"):
            if direction not in found or direction == back or direction == "north":
                continue
            if off_street(room, direction):
                continue
            if on_street(room, direction, word):
                STAGE = "done"
                return direction
    for direction in ("southwest", "southeast", "west", "south", "northeast", "east"):
        if direction not in found or direction == back or off_street(room, direction):
            continue
        if on_street(room, direction, "endless"):
            return direction
    return ""


def main() -> None:
    came = "south"
    for _ in range(25):
        room = fresh_room()
        if "obvious exit" not in room.lower():
            h.halt("no room")
        remember(room)
        low = body(room)
        if STAGE == "done" or ("onion" in low and "gate" in low and "endless" not in low):
            print("DONE gate", flush=True)
            return
        fight(room)
        step = pick(room, came)
        if not step:
            print(f"HALT exits={h.exits_of(room)}", flush=True)
            return
        chunk = h.send(step)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            h.halt(f"blocked {step}")
        came = step
        print(f"{STAGE} {step}", flush=True)
        if STAGE == "done":
            room = fresh_room()
            remember(room)
            print("DONE gate", flush=True)
            return
    print("HALT length", flush=True)


if __name__ == "__main__":
    main()
