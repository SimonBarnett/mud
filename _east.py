"""Keep east until a room names Euphrasy. If east is not printed, take the
street continuation (Washer Way southeast), never the red house or Unreal Estate.
"""
import hunt_loop as h
from _circhunt import BACK, fresh_room
from _dethunt import off_street

BAD = ("house", "shop", "unreal", "sator", "bridge", "shack", "building")


def body(room: str) -> str:
    low = room.lower()
    at = low.rfind("obvious exit")
    return low[:at] if at >= 0 else low


def fight(room: str) -> None:
    ids = h.living_ids(room)
    if not ids:
        return
    name = ids[0].lower()
    if any(word in name for word in ("troll", "old lady", "old ladies")):
        h.status(f"skip {ids[0]}")
        return
    h.fight_room(room)


def clause(room: str, direction: str) -> str:
    low = body(room)
    for part in low.split("."):
        if direction not in part:
            continue
        start = part.find(direction)
        return part[start:]
    return ""


def bad_exit(room: str, direction: str) -> bool:
    text = clause(room, direction)
    return any(word in text for word in BAD) or off_street(room, direction)


def main() -> None:
    came = "southeast"
    for _ in range(20):
        room = fresh_room()
        if "obvious exit" not in room.lower():
            h.halt("no room")
        low = body(room)
        if "euphrasy" in low:
            print("DONE euphrasy", flush=True)
            return
        fight(room)
        found = h.exits_of(room)
        back = BACK.get(came, "")
        step = ""
        if "east" in found and "east" != back and not bad_exit(room, "east"):
            step = "east"
        else:
            for direction in ("southeast", "northeast", "east", "south", "north"):
                if direction not in found or direction == back or bad_exit(room, direction):
                    continue
                step = direction
                break
        if not step:
            print(f"HALT exits={found}", flush=True)
            return
        chunk = h.send(step)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            h.halt(f"blocked {step}")
        came = step
        print(step, flush=True)
    print("HALT length", flush=True)


if __name__ == "__main__":
    main()
