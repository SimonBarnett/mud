"""Esoteric to Lobbin Clout, Dolly Sisters, then southwest and south into
the Zephire general store. Save each room. Stop inside the store.
"""
import re

import hunt_loop as h
import route_graph
from _circhunt import BACK, fresh_room
from _dethunt import off_street
from _hop import body, fight, sentence_has
from _span import ORDER

STAGE = "esoteric"


def room_name(room: str) -> str:
    text = body(room)
    for part in re.split(r"[.;]", text):
        part = part.strip()
        if len(part) < 12:
            continue
        if any(word in part for word in ("lit up", "chilly", "summer", "wind", "cloud", "moon")):
            continue
        return part[:180]
    return text[:180].strip()


def remember(room: str) -> None:
    name = room_name(room)
    if not name:
        return
    exits = {direction: "" for direction in h.exits_of(room)}
    route_graph.save_room(name, exits)


def leads(room: str, direction: str, needle: str) -> bool:
    """The street name has to sit in this exit's own clause."""
    token = direction
    for part in body(room).split("."):
        if needle not in part:
            continue
        hit = re.search(rf"\b{token}\b", part)
        if not hit:
            continue
        start = hit.start()
        rest = part[start + len(token):]
        nxt = re.search(
            r"\b(?:north|south|east|west|northeast|northwest|southeast|southwest)\b",
            rest,
        )
        clause = part[start: start + len(token) + (nxt.start() if nxt else len(rest))]
        before = part[:start]
        prev = None
        for earlier in re.finditer(
            r"\b(?:north|south|east|west|northeast|northwest|southeast|southwest)\b",
            before,
        ):
            prev = earlier
        head = before[prev.end():] if prev else before
        if needle in clause or needle in head:
            return True
    return False


def along(room: str, found: list[str], came: str, *needles: str) -> str:
    back = BACK.get(came, "")
    for direction in ORDER:
        if direction not in found or direction == back or off_street(room, direction):
            continue
        if any(leads(room, direction, needle) for needle in needles):
            return direction
    # A two-exit street: the exit that is not the door we used.
    left = [d for d in found if d != back and not off_street(room, d)]
    if len(left) == 1 and any(needle in body(room) for needle in needles):
        return left[0]
    return ""


def pick(room: str, came: str) -> str:
    global STAGE
    found = h.exits_of(room)
    low = body(room)
    if STAGE == "esoteric":
        for direction in ORDER:
            if direction in found and direction != BACK.get(came, "") and leads(room, direction, "lobbin") and not off_street(room, direction):
                STAGE = "lobbin"
                return direction
        if "northwest" in found and leads(room, "northwest", "esoteric") and BACK.get(came) != "northwest":
            return "northwest"
        return along(room, found, came, "esoteric")
    if STAGE == "lobbin":
        for direction in ORDER:
            if direction in found and direction != BACK.get(came, "") and leads(room, direction, "dolly") and not off_street(room, direction):
                STAGE = "dolly"
                return direction
        return along(room, found, came, "lobbin")
    if STAGE == "dolly":
        for direction in ORDER:
            if direction in found and direction != BACK.get(came, "") and leads(room, direction, "zephire") and not off_street(room, direction):
                STAGE = "zephire"
                return direction
        step = along(room, found, came, "dolly")
        if step:
            return step
        back = BACK.get(came, "")
        for direction in ("southwest", "south", "west", "southeast"):
            if direction in found and direction != back and not off_street(room, direction):
                return direction
        return ""
    if STAGE == "zephire":
        if "general store" in low or "quaint store" in low:
            return ""
        if (
            "southwest" in found
            and BACK.get(came) != "southwest"
            and leads(room, "southwest", "store")
        ):
            STAGE = "store"
            return "southwest"
        return along(room, found, came, "zephire")
    if STAGE == "store":
        if "south" in found and not off_street(room, "south"):
            STAGE = "inside"
            return "south"
        return ""
    return ""


def main() -> None:
    global STAGE
    came = ""
    room = fresh_room()
    low = body(room)
    if "dolly" in low:
        STAGE = "dolly"
        if "exit north" in low:
            came = "south"
    elif "lobbin" in low:
        STAGE = "lobbin"
        if "north" in h.exits_of(room) and "south" in h.exits_of(room):
            came = "south"
    for _ in range(80):
        room = fresh_room()
        if "obvious exit" not in room.lower():
            h.halt("no room")
        remember(room)
        low = body(room)
        if STAGE == "inside" or (("general store" in low or "quaint store" in low) and "zephire" in low):
            print("DONE store", flush=True)
            return
        fight(room)
        step = pick(room, came)
        if not step:
            if "general store" in low or "quaint store" in low:
                print("DONE store", flush=True)
                return
            print(f"HALT {STAGE} exits={h.exits_of(room)}", flush=True)
            return
        chunk = h.send(step)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            h.halt(f"blocked {step}")
        came = step
        print(f"{STAGE} {step}", flush=True)
    print("HALT length", flush=True)


if __name__ == "__main__":
    main()
