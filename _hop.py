"""East onto Hopper, then Euphrasy, Esoteric, Lobbin Clout, Dolly Sisters,
Zephire, Upper Broadway, Endless Street to the gate, then northeast to Filigree.

A street name is taken only when that compass word is the exit, not a label
such as "west end". Shops, smithies, and up are never used.
"""
import re

import hunt_loop as h
from _circhunt import BACK, fresh_room, sell_if_store
from _dethunt import off_street
from _span import ORDER

STAGE = "euphrasy"
TURNS = ["southwest", "southwest", "south"]
WORD = {
    "north": r"north(?:wards|ward|erly)?",
    "south": r"south(?:wards|ward|erly)?",
    "east": r"east(?:wards|ward|erly)?",
    "west": r"west(?:wards|ward|erly)?",
    "northeast": r"northeast(?:wards|ward|erly)?",
    "northwest": r"northwest(?:wards|ward|erly)?",
    "southeast": r"southeast(?:wards|ward|erly)?",
    "southwest": r"southwest(?:wards|ward|erly)?",
}


def body(room: str) -> str:
    low = room.lower()
    at = low.rfind("obvious exit")
    return low[:at] if at >= 0 else low


def nearest(text: str, first: bool) -> str:
    best = ""
    at = 10**9 if first else -1
    for direction, token in WORD.items():
        for match in re.finditer(rf"\b{token}\b", text):
            if first and match.start() < at:
                at = match.start()
                best = direction
            elif not first and match.start() > at:
                at = match.start()
                best = direction
    return best


def sentence_has(room: str, direction: str, *words: str) -> bool:
    """True when this exit, not a 'west end' label, is the way to those words."""
    token = WORD[direction]
    for part in re.split(r"[.;]", body(room)):
        if not all(word in part for word in words):
            continue
        if not re.search(rf"\b{token}\b", part):
            continue
        # "west end of Hopper" names the room. It is not the west exit.
        if re.search(rf"\b{token}\s+end\b", part) and not re.search(
            rf"\b(?:to the |continues |leading |leads |heads |runs |along )\b{token}\b",
            part,
        ):
            continue
        # "continues west, where the Plaza lies, and northeast" is two exits.
        match = re.search(rf"\b{token}\b", part)
        nxt = re.search(
            r"\b(?:north|south|east|west|northeast|northwest|southeast|southwest)(?:wards|ward|erly)?\b",
            part[match.end():],
        )
        clause = part[match.start(): match.end() + nxt.start()] if nxt else part[match.start():]
        if "plaza" in clause or "broken moons" in clause:
            continue
        return True
    return False


def fight(room: str) -> None:
    ids = h.living_ids(room)
    if not ids:
        return
    name = ids[0].lower()
    if any(word in name for word in ("troll", "old lady", "old ladies")):
        h.status(f"skip {ids[0]}")
        return
    h.fight_room(room)


def along(room: str, found: list[str], came: str, *needles: str) -> str:
    back = BACK.get(came, "")
    for direction in ORDER:
        if direction not in found or direction == back or off_street(room, direction):
            continue
        if any(sentence_has(room, direction, needle) for needle in needles):
            return direction
    return ""


def named(room: str, found: list[str], came: str, needle: str, allow_blocked: bool = False) -> str:
    back = BACK.get(came, "")
    for direction in ORDER:
        if direction not in found or direction == back:
            continue
        if not allow_blocked and off_street(room, direction):
            continue
        if sentence_has(room, direction, needle):
            return direction
    return ""


def follow_named(room: str, found: list[str], came: str, low: str) -> str:
    """Parsnip Place, the Hippo, Five Ways, Quirm Street, Cheap Street, Short Street."""
    global STAGE
    order = ("parsnip", "hippo", "five", "quirm", "cheap", "short")
    here = {"parsnip": "parsnip", "hippo": "hippo", "five": "five ways", "quirm": "quirm", "cheap": "cheap", "short": "short"}
    nxt = {"parsnip": "hippo", "hippo": "five ways", "five": "quirm", "quirm": "cheap", "cheap": "short", "short": ""}
    if STAGE not in here:
        return ""
    target = nxt[STAGE]
    if target and target in low:
        STAGE = order[order.index(STAGE) + 1]
        return follow_named(room, found, came, low)
    if STAGE == "short" and "short" in low:
        return ""
    if target:
        step = named(room, found, came, target, allow_blocked=(target == "hippo"))
        if step:
            return step
    step = named(room, found, came, here[STAGE], allow_blocked=(STAGE == "hippo"))
    if step:
        return step
    return street_on(room, found, came)


def street_on(room: str, found: list[str], came: str) -> str:
    """Any printed street exit that is not the door we just used."""
    back = BACK.get(came, "")
    for direction in ("northeast", "north", "east", "northwest", "southeast", "south", "west", "southwest"):
        if direction in found and direction != back and not off_street(room, direction):
            return direction
    return ""


def pick(room: str, came: str) -> str:
    global STAGE
    found = h.exits_of(room)
    low = body(room)
    if STAGE == "hopper" and "eastern side of the plaza" in low and "east" in found:
        STAGE = "hopper"
        return "east"
    if STAGE == "hopper" and len(found) == 1 and any(word in low for word in ("shack", "bed", "no windows")):
        return found[0]
    if STAGE == "hopper" and "wood bridge" in low and "west" in found:
        return "west"
    if STAGE == "hopper" and "washer way leads off southeast" in low and "southeast" in found:
        return "southeast"
    if STAGE == "hopper" and "unreal estate" in low and "hopper street" not in low:
        return ""
    if STAGE == "hopper" and "washer way" in low and "hopper" in low and "west" in found and not off_street(room, "west"):
        return "west"
    if STAGE == "hopper" and "washer way" in low:
        for direction in ("southeast", "south"):
            if direction in found and not off_street(room, direction) and direction != BACK.get(came, ""):
                if not sentence_has(room, direction, "house") and not sentence_has(room, direction, "shop"):
                    return direction
        return ""
    if STAGE == "hopper":
        if "south" in found and sentence_has(room, "south", "euphrasy"):
            STAGE = "euphrasy"
            return "south"
        step = along(room, found, came, "hopper")
        if step:
            return step
        if "southwest" in found and not off_street(room, "southwest") and BACK.get(came) != "southwest":
            if sentence_has(room, "southwest", "centre") or sentence_has(room, "southwest", "hopper"):
                return "southwest"
        return ""
    if STAGE == "euphrasy":
        if "west" in found and sentence_has(room, "west", "esoteric"):
            STAGE = "esoteric"
            return "west"
        if "south" in found and not off_street(room, "south") and BACK.get(came) != "south":
            return "south"
        return along(room, found, came, "euphrasy")
    if STAGE == "esoteric":
        for direction in ORDER:
            if direction in found and sentence_has(room, direction, "lobbin") and not off_street(room, direction):
                STAGE = "lobbin"
                return direction
        return along(room, found, came, "esoteric")
    if STAGE == "lobbin":
        for direction in ORDER:
            if direction in found and sentence_has(room, direction, "zephire") and not off_street(room, direction):
                STAGE = "zephire"
                return direction
        if "dolly" in low:
            step = along(room, found, came, "dolly")
            if step:
                return step
        return along(room, found, came, "lobbin")
    if STAGE == "zephire":
        for direction in ORDER:
            if direction in found and sentence_has(room, direction, "upper broadway") and not off_street(room, direction):
                STAGE = "turns"
                return direction
        return along(room, found, came, "zephire")
    if STAGE == "turns":
        while TURNS:
            direction = TURNS[0]
            if direction in found and direction != BACK.get(came, "") and not off_street(room, direction):
                TURNS.pop(0)
                if not TURNS:
                    STAGE = "broadway"
                return direction
            TURNS.pop(0)
        STAGE = "broadway"
    if STAGE == "broadway":
        step = along(room, found, came, "endless")
        if step:
            STAGE = "endless"
            return step
        step = along(room, found, came, "upper broadway", "broadway")
        if step:
            return step
        return ""
    if STAGE == "endless":
        step = named(room, found, came, "onion") or named(room, found, came, "gate")
        if step:
            STAGE = "parsnip"
            return step
        if "west" in found and BACK.get(came) != "west" and not off_street(room, "west"):
            if sentence_has(room, "west", "endless") or "endless" in low:
                return "west"
        return along(room, found, came, "endless")
    step = follow_named(room, found, came, low)
    if step:
        return step
    return ""


def main() -> None:
    came = ""
    for _ in range(200):
        room = fresh_room()
        if "obvious exit" not in room.lower():
            h.halt("no room")
        if sell_if_store(room):
            room = fresh_room()
        fight(room)
        step = pick(room, came)
        if not step:
            if STAGE == "short" and "short" in body(room):
                print("DONE short", flush=True)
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
