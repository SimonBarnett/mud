"""Deterministic hunt of the saved Ankh route.

Each step is the saved direction. A step that is not a printed exit stops
the hunt. The saved route is not rewritten. After each arrival the Daftjunk
minimap stamp is checked against the room.
"""
import re
import sys
import time

import daftjunk_minimap
import disc_db
import hunt_loop as h
import _circhunt as circ

ROUTE = "Ankh"
LOG = h.ROOT / "ankhhunt.log"
PIDFILE = h.ROOT / "ankhhunt.pid"
STEP = daftjunk_minimap.STEP

# Interiors the saved Ankh route does not enter. Street text that only names
# a nearby shop, guild, or the Drum is not a match.
BAD_ROOM = (
    "ripped linen",
    "sagging canvas",
    "entrance hall of the magical supplies",
    "hallway of the magical supplies",
    "ground floor hallway of the magical supplies",
    "great hall of unseen university",
    "leatherworking tent",
    "this is blood alley",
    "main bar of the mended drum",
    "inside the mended drum",
    "cabbage field",
    "small courtyard extends",
    "huge forge sitting",
    "retail part of the armoury",
    "watch house",
    "lancrastian farmers",
)


def log(line: str) -> None:
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")


def here() -> str:
    text = h.plain(h.console()[-80000:])
    low = text.lower()
    cut = h.last_echo_at(text)
    boot = low.rfind("booted out")
    if boot > cut:
        nl = text.find("\n", boot)
        return text[nl + 1 :] if nl >= 0 else text
    if cut >= 0:
        nl = text.find("\n", cut)
        text = text[nl + 1 :] if nl >= 0 else text
    return text


def has_room(room: str) -> bool:
    return "obvious exit" in room.lower()


def room_now(previous: str = "") -> str:
    deadline = time.time() + 8
    while time.time() < deadline:
        room = here()
        if has_room(room):
            return room
        time.sleep(0.2)
    if previous and has_room(previous):
        return previous
    text = h.plain(h.console())
    at = text.lower().rfind("obvious exit")
    if at >= 0:
        return text[max(0, at - 1800) :]
    return here()


def load():
    return [direction for direction, _note in disc_db.load_route(ROUTE)]


def flat(room: str) -> str:
    return " ".join(room.lower().split())


def at_hq(room: str) -> bool:
    low = flat(room)
    return "entrance to the headquarters" in low and "robert hatchett" in low


def in_filigree(room: str) -> bool:
    low = flat(room)
    body = low.split("obvious exit")[0]
    return "quaint store" in body and "counter" in body and h.exits_of(room) == ["north"]


def sell_stop(room: str) -> bool:
    return circ.in_gen_store(room) or in_filigree(room)


def allowed_shop(room: str) -> bool:
    low = flat(room)
    return any(
        phrase in low
        for phrase in (
            "brightly coloured cloth",
            "olson shinbiter",
            "cuddly, stuffed animals",
            "quaint store on filigree",
        )
    )


def forbidden(room: str) -> str:
    if sell_stop(room) or allowed_shop(room):
        return ""
    low = flat(room)
    for phrase in BAD_ROOM:
        if phrase not in low:
            continue
        if phrase == "watch house" and (
            "treacle mine road" in low
            or "clear sky" in low
            or "land is lit" in low
            or "pseudopolis yard" in low
            or "watch house is visible" in low
        ):
            continue
        # Endless Street names the cabbage fields beyond the wall. That is
        # still the street, not a field room.
        if phrase == "cabbage field" and "endless street" in low and "cabbage fields outside" in low:
            continue
        return phrase
    return ""


def swim_only(room: str, step: str) -> bool:
    """True when the room prints swim <dir> and not the bare direction."""
    low = flat(room)
    at = low.rfind("obvious exit")
    if at < 0 or step not in STEP:
        return False
    blob = low[at:].split(">")[0]
    swim = re.search(rf"\bswim {re.escape(step)}\b", blob)
    bare = re.search(rf"(?<!swim )\b{re.escape(step)}\b", blob)
    return bool(swim and not bare)


def can_go(room: str, step: str) -> bool:
    if swim_only(room, step):
        return False
    if step in h.exits_of(room):
        return True
    if step not in ("out", "backward"):
        return False
    low = flat(room)
    return step in low or "front door" in low or "only obvious exit is backward" in low


def map_fix() -> dict:
    return daftjunk_minimap.locate(h.console())


def map_line(fix: dict) -> str:
    return f"MAP {fix.get('map')}:{fix.get('x')}:{fix.get('y')}"


def map_key(name: str) -> str:
    return " ".join((name or "").replace("_", " ").replace("-", " ").lower().split())


def check_map(room: str, step: str, prev: dict | None) -> dict:
    fix = map_fix()
    log(map_line(fix))
    if at_hq(room):
        # Quow places the Palace Guard lobby at AM Warriors 135,105.
        # The older Daftjunk landmark used AM_Warriors 187,109.
        if map_key(str(fix.get("map") or "")) != "am warriors" or (
            fix.get("x"),
            fix.get("y"),
        ) not in ((135, 105), (187, 109)):
            log(f"MAPFAULT headquarters shows {map_line(fix)}")
            raise SystemExit(2)
        return fix
    indoor = daftjunk_minimap.indoor_map_for(room)
    if indoor:
        if map_key(str(fix.get("map") or "")) != map_key(indoor) or fix.get("x") is None:
            log(f"MAPFAULT indoor {indoor} shows {map_line(fix)}")
            raise SystemExit(2)
    elif h.outdoors(room) or "gate to the patrician" in flat(room):
        if fix.get("map") != "Ankh-Morpork" or fix.get("x") is None:
            log(f"MAPFAULT outdoor room shows {map_line(fix)}")
            raise SystemExit(2)
    stamp = indoor or str(fix.get("map") or "Ankh-Morpork")
    if map_key(stamp) == "am docks":
        stamp = "AM_Docks"
    confirmed = daftjunk_minimap.landmark(room) or daftjunk_minimap.shop_match(stamp, room)
    if (
        prev
        and step in STEP
        and not confirmed
        and prev.get("map") == fix.get("map")
        and prev.get("x") is not None
        and fix.get("x") is not None
    ):
        dx = int(fix["x"]) - int(prev["x"])
        dy = int(fix["y"]) - int(prev["y"])
        sx, sy = STEP[step]
        if dx == 0 and dy == 0:
            log(f"MAPFAULT {step} did not move the marker")
            raise SystemExit(2)
        if dx * sx + dy * sy <= 0:
            log(f"MAPFAULT {step} moved {dx},{dy} from {prev.get('x')},{prev.get('y')}")
            raise SystemExit(2)
        # A street can be drawn along one map axis even when the exit is diagonal.
        if (sx and dx * sx < 0) or (sy and dy * sy < 0):
            log(f"MAPFAULT {step} moved {dx},{dy} from {prev.get('x')},{prev.get('y')}")
            raise SystemExit(2)
    return fix


def main() -> None:
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    steps = load()
    LOG.write_text("", encoding="utf-8")
    PIDFILE.write_text(str(__import__("os").getpid()), encoding="utf-8")
    log(f"LONG {ROUTE} steps={len(steps)} start={start}")
    room = room_now()
    if not has_room(room):
        log("FAULT no room")
        raise SystemExit(2)
    if start == 0 and not at_hq(room):
        log("FAULT not at Hatchett")
        raise SystemExit(2)

    prev = check_map(room, "", None)
    i = start
    seen = len(h.console())
    while i < len(steps):
        step = steps[i]
        number = i + 1
        if not has_room(room):
            room = room_now()
        bad = forbidden(room)
        if bad:
            log(f"FAULT left the street {bad}")
            raise SystemExit(2)
        if at_hq(room) and step == "southwest":
            log(f"FAULT {number} southwest would enter the courtyard")
            raise SystemExit(2)

        pair = h.hp_pair(h.console()[-4000:])
        state = "ok"
        mark = len(h.console())
        if sell_stop(room):
            state = "store"
        elif h.below_70(pair):
            state = "bail"
            log(f"hp under 70 {pair[0]}/{pair[1]}")
        else:
            mark = len(h.console())
            with h.fight_anywhere():
                ended = h.fight_room(room)
            if ended == "bail":
                state = "bail"
            elif ended == "fled":
                log(f"FAULT fled before {number} {step}")
                raise SystemExit(2)
            fresh = here()
            if has_room(fresh):
                room = fresh
            elif ended in ("bail", "fled"):
                room = room_now(room)
            seen = len(h.console())

        if state == "bail":
            log(f"bail before {number} {step}")
            trio = steps[i : i + 3]
            if not has_room(room):
                room = room_now()
            if trio and not can_go(room, trio[0]):
                log(f"FAULT bail {number} {trio[0]} not in {h.exits_of(room)}")
                raise SystemExit(2)
            taken = h.route_retreat(trio)
            for retreated in taken:
                i += 1
                log(f"{i} {retreated} bail")
                room = here()
                if not has_room(room):
                    room = room_now(room)
                bad = forbidden(room)
                if bad:
                    log(f"FAULT entered {bad} at {i}")
                    raise SystemExit(2)
                prev = check_map(room, retreated, prev)
            seen = len(h.console())
            continue

        if sell_stop(room):
            circ.sell_loot()
            log("SOLD")
            room = room_now(room)

        if not can_go(room, step):
            log(f"FAULT {number} {step} not in {h.exits_of(room)}")
            raise SystemExit(2)
        h.send(step)
        i += 1
        log(f"{i} {step} {state}")
        room = here()
        if not has_room(room):
            room = room_now(room)
        bad = forbidden(room)
        if bad:
            log(f"FAULT entered {bad} at {i}")
            raise SystemExit(2)
        prev = check_map(room, step, prev)
        seen = len(h.console())

    if not has_room(room):
        room = room_now()
    if at_hq(room):
        log("CIRCUIT DONE")
        return
    log("FAULT circuit ended away from Hatchett")
    raise SystemExit(2)


if __name__ == "__main__":
    try:
        main()
    except SystemExit as exc:
        if exc.code not in (0, None):
            log(f"HALT exit {exc.code}")
        raise
