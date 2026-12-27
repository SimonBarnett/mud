"""Deterministic hunt of the saved Morpork route.

Each step is the saved direction. A step that is not a printed exit stops
the hunt. The saved route is not rewritten. Sell stops are the Elm Street
general shop, Holbrook's, Hartley's, and the Filigree quaint store.
"""
import re
import sys
import time

import disc_db
import hunt_loop as h
import _circhunt as circ

ROUTE = "Morpork"
LOG = h.ROOT / "morpork.log"
PIDFILE = h.ROOT / "morpork.pid"

# Interiors that are not a Morpork sell stop. Street text that only names a
# nearby shop, guild, or the Drum is not a match.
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
    "newest scabbard shop",
    "stop losing your way",
    "smell of baking bread",
    "somewhat cramped store",
    "plush interior of the guild of merchants",
    "main hall of the apex club",
    "gravel path that passes between esoteric",
    "courtyard at the approximate centre of the building",
    "cosy livingroom",
    "main living area of the small",
    "floor is finished pine board",
    "shop is unusually dark",
    "shop has seen better days",
    "complete mess. clothes are scattered",
    "shanty stall",
    "lancrastian farmers",
)


def log(line: str) -> None:
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")


def here() -> str:
    # The live room is at the end of the console. Stripping the whole log is slow.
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


def look() -> str:
    h.send("look")
    deadline = time.time() + 20
    while time.time() < deadline:
        room = here()
        if has_room(room):
            return room
        time.sleep(0.2)
    return here()


def has_room(room: str) -> bool:
    return "obvious exit" in room.lower()


def room_now(previous: str = "") -> str:
    """Use the room text already printed. Do not look after entering or fighting."""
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
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT s.direction
            FROM dbo.route r
            JOIN dbo.route_step s ON s.route_id = r.route_id
            WHERE r.name = ?
            ORDER BY s.step_no
            """,
            ROUTE,
        )
        return [row[0] for row in cur.fetchall()]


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
    low = flat(room)
    body = low.split("obvious exit")[0]
    exits = h.exits_of(room)
    if circ.in_gen_store(room) or in_filigree(room):
        return True
    if "general shop" in body and "elm" in body and exits == ["south"]:
        return True
    # Ms Holbrook is named after the exit line, so the shop body alone misses her.
    if "holbrook" in low and exits == ["west"]:
        return True
    if "hartley" in body and exits == ["south"]:
        return True
    if "mrs green" in low or "second-hand" in low or "second hand" in low or "pohs dnah" in low:
        return "counter" in low or "rocking" in low or exits == ["north"]
    return False


def forbidden(room: str) -> str:
    if sell_stop(room):
        return ""
    low = flat(room)
    for phrase in BAD_ROOM:
        if phrase not in low:
            continue
        # Street rooms can name the Watch House while the character is still outside.
        if phrase == "watch house" and (
            "treacle mine road" in low
            or "clear sky" in low
            or "land is lit" in low
            or "pseudopolis yard" in low
            or "watch house is visible" in low
        ):
            continue
        return phrase
    return ""


def can_go(room: str, step: str) -> bool:
    if step in h.exits_of(room):
        return True
    if step != "out":
        return False
    low = flat(room)
    return " out" in f" {low}" or "front door" in low


def refuse_step(room: str, step: str, number: int) -> str:
    low = flat(room)
    last = len(load())
    if at_hq(room) and step != "northeast" and number != last:
        return f"{number} {step} is not the headquarters street exit"
    if step == "east" and "eastern edge" in low and "sator" in low:
        return f"{number} east would enter the emporium"
    if step == "east" and "southeast corner of sator" in low:
        return f"{number} east would leave the square"
    if step == "west" and "centre of sator square" in low and "unseen university" in low:
        return f"{number} west would enter the university"
    if (
        step == "west"
        and "west side of the plaza of broken moons" in low
        and "southwest side of the plaza of broken moons" not in low
    ):
        return f"{number} west would enter the leather tent"
    if step == "east" and "hubwards gate" in low:
        return f"{number} east would enter the cabbage fields"
    if step in ("north", "south") and "just outside the mended drum" in low:
        return f"{number} {step} would enter the drum"
    if step == "north" and "shelox" in low and "filigree" in low:
        return f"{number} north would enter shelox"
    if step == "north" and "black-painted shop" in low:
        return f"{number} north would enter the dark shop"
    if step == "northwest" and "brass plaque is on the northwest wall" in low:
        return f"{number} northwest would enter the club"
    if step == "south" and "path passes through a gate" in low:
        return f"{number} south would enter the club"
    if step == "east" and "junction of lobbin clout and whilom" in low:
        return f"{number} east would enter the cabbage restaurant"
    if step == "west" and "dilapidated pub" in low and "hubwards gate" in low:
        return f"{number} west would enter the pub"
    if step.startswith("enter "):
        return f"{number} {step} would leave the street"
    if step == "west" and "doorway in the west wall leading into a curious shop" in low:
        return f"{number} west would enter the shop"
    if step == "west" and "ada woonsocket" in low:
        return f"{number} west would enter the translation shop"
    if (
        step == "north"
        and "northeast corner of the plaza of broken moons" in low
        and "heavy bars over the windows to the north" in low
    ):
        return f"{number} north would enter the barred shop"
    if step == "northwest" and "northwestern extreme of upper broadway" in low and number < last - 1:
        return f"{number} northwest would enter the palace gate"
    if step == "southwest" and "gate to the patrician" in low and number < last:
        return f"{number} southwest would enter headquarters"
    if step == "southwest" and "building to the southwest" in low and "widdershins broadway" in low:
        return f"{number} southwest would enter the bank"
    if step == "south" and "house that's been built into the city wall" in low:
        return f"{number} south would enter the wall house"
    if step == "east" and "scabbard shop is open for business" in low:
        return f"{number} east would enter the scabbard shop"
    if step == "north" and "door leading into a shop" in low and "losing street" in low:
        return f"{number} north would enter the map shop"
    if step == "northeast" and "armoury stands proudly to the northeast" in low:
        return f"{number} northeast would enter the armoury"
    if step == "south" and "to the south is a small shop" in low and "tenth egg" in low:
        return f"{number} south would enter the clothes shop"
    if step == "east" and "merchants' guild" in low and "baker street" in low:
        return f"{number} east would enter the merchants guild"
    if (
        step == "north"
        and "it's dark here, isn't it" in low
        and set(h.exits_of(room)) == {"east", "north", "southwest"}
    ):
        return f"{number} north would enter the house"
    if step == "east" and "sign above the door to the east" in low and "baker street" in low:
        return f"{number} east would enter the bakery"
    if step == "northwest" and "shop lies in the building to the northwest" in low and "endless street" in low:
        return f"{number} northwest would enter the leather shop"
    return ""


HIT_YOU = re.compile(
    r"^(?:the |a |an )?(.+?) (?:hits|slices|cuts|kicks|bites|stabs|crushes|punches|claws|smashes|pierces|impales|scratches|slashes) you\b",
    re.I,
)
ATTACK = re.compile(
    r">> '(?:iai|slice|smash|pierce|slash|crush|impale|behead|shove|trip|feint|riposte) ([^']+)",
    re.I,
)


def unprovoked_attacker(chunk: str) -> str:
    """Return the attacker if something hit us that we did not attack."""
    attacked = set()
    for match in ATTACK.finditer(chunk):
        words = match.group(1).lower().replace(" with sabre", "").replace(" with club", "")
        words = words.split(" at ")[0].strip()
        if words:
            attacked.add(words.split()[-1])
            attacked.add(words)
    for raw in chunk.splitlines():
        line = h.plain(raw).strip()
        if line.lower().startswith("you "):
            continue
        match = HIT_YOU.search(line)
        if not match:
            continue
        name = match.group(1).lower().strip()
        last = name.split()[-1]
        if last not in attacked and name not in attacked:
            return last
    return ""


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
        why = refuse_step(room, step, number)
        if why:
            log(f"FAULT {why}")
            raise SystemExit(2)

        pair = h.hp_pair(h.console()[-4000:])
        state = "ok"
        mark = len(h.console())
        if sell_stop(room):
            state = "store"
        elif h.unprovoked_damage(h.plain(h.console()[seen:]), ""):
            state = "bail"
            log("hit by unpulled mob")
        elif h.below_70(pair):
            state = "bail"
            log(f"hp under 70 {pair[0]}/{pair[1]}")
        else:
            ids = h.living_ids(room)
            troll = next((name for name in ids if "troll" in name.lower()), "")
            if troll:
                state = "skip"
                log(f"skip {troll}")
            else:
                mark = len(h.console())
                # The user said the whole Morpork route is outdoors.
                with h.fight_anywhere():
                    ended = h.fight_room(room)
                if ended == "bail":
                    state = "bail"
                elif ended == "fled":
                    # Shake already left the fight room. The next saved step
                    # would be taken from the wrong room.
                    log(f"FAULT fled before {number} {step}")
                    raise SystemExit(2)
                fresh = here()
                chunk = h.plain(h.console()[mark:]).lower()
                pulled = ""
                for line in h.plain(h.console()[mark:]).splitlines():
                    low = line.lower()
                    if ">> 'clubiai " in low or ">> 'iai " in low or ">> 'consider " in low:
                        pulled = low.split("'", 2)[1].split()[1]
                if ended != "bail" and h.unprovoked_damage(h.plain(h.console()[mark:]), pulled):
                    state = "bail"
                    log("hit by unpulled mob")
                if has_room(fresh):
                    room = fresh
                elif ended in ("bail", "fled") or "you kill" in chunk or "iai " in chunk:
                    room = room_now(room)
                seen = len(h.console())

        if state == "bail":
            trio = steps[i : i + 3]
            if not has_room(room):
                room = room_now()
            if trio and not can_go(room, trio[0]):
                log(f"FAULT bail {i + 1} {trio[0]} not in {h.exits_of(room)}")
                raise SystemExit(2)
            taken = h.route_retreat(trio)
            for step in taken:
                i += 1
                log(f"{i} {step} bail")
            room = here()
            if not has_room(room):
                room = room_now(room)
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
