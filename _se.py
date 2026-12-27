"""Southeast is Endless Street. Follow it to the Onion Gate."""
import re

import hunt_loop as h
from _circhunt import BACK, fresh_room
from _dethunt import off_street
from _endless import on_street
from _hop import body, fight

STAGE = "toward"


def pick(room: str, came: str) -> str:
    global STAGE
    found = h.exits_of(room)
    low = body(room)
    back = BACK.get(came, "")
    if "endless" in low:
        STAGE = "endless"
    if STAGE == "endless" and ("gate" in low or "onion" in low):
        for word in ("gate", "onion"):
            for direction in ("southeast", "west", "southwest", "south", "east", "northwest", "north", "northeast"):
                if direction in found and direction != back and not off_street(room, direction) and on_street(room, direction, word):
                    STAGE = "done"
                    return direction
    if "southeast" in found and back != "southeast" and not off_street(room, "southeast"):
        clause = ""
        for part in low.split("."):
            if re.search(r"\bsoutheast\b", part):
                clause = part
                break
        if not any(word in clause for word in ("shop", "house", "alley", "whilom", "pub")):
            return "southeast"
    for direction in ("southeast", "northeast", "south", "east", "north", "southwest", "west", "northwest"):
        if direction in found and direction != back and not off_street(room, direction):
            if on_street(room, direction, "endless") or on_street(room, direction, "zephire"):
                return direction
    return ""


def main() -> None:
    came = "east"
    for _ in range(30):
        room = fresh_room()
        if "obvious exit" not in room.lower():
            h.halt("no room")
        low = body(room)
        if STAGE == "done" or ("gate" in low and STAGE == "endless" and "to the" not in low[low.find("gate") - 20: low.find("gate")]):
            print("DONE gate", flush=True)
            return
        fight(room)
        step = pick(room, came)
        if not step:
            print(f"HALT {STAGE} exits={h.exits_of(room)}", flush=True)
            return
        chunk = h.send(step)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            h.halt(f"blocked {step}")
        came = step
        print(f"{STAGE} {step}", flush=True)
        if STAGE == "done":
            print("DONE gate", flush=True)
            return
    print("HALT length", flush=True)


if __name__ == "__main__":
    main()
