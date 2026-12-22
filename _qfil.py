"""Area hunt: map door text finds singleton targets. If none, move to a vision extent and scan again."""
import builtins
import os
import re
import time
from pathlib import Path

import hunt_loop as h
import area_locations as locations

LOG = Path(r"C:\mud\play-console.txt")
RUNLOG = Path(r"C:\mud\areahunt.log")
PIDFILE = Path(r"C:\mud\areahunt.pid")

_builtin_print = builtins.print


def print(*args, **kwargs):
    """Mirror area-hunt output into areahunt.log for the monitor."""
    _builtin_print(*args, **kwargs)
    text = " ".join(str(arg) for arg in args)
    with RUNLOG.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(text + "\n")


# Fixed tie order, so equal-length choices are made the same way every run.
DIR_ORDER = (
    "north", "northeast", "east", "southeast",
    "south", "southwest", "west", "northwest", "up", "down",
)


def path_key(steps) -> tuple:
    return tuple(DIR_ORDER.index(step) if step in DIR_ORDER else len(DIR_ORDER) for step in steps)

NUMS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}
DIR = r"(?:northeast|northwest|southeast|southwest|north|south|east|west|up|down)"
NUM = r"(?:one|two|three|four|five|six|seven|eight|nine|ten)"
STEP = rf"{NUM} {DIR}"
LOC = rf"{STEP}(?:(?:,| and) {STEP})*"
CLAUSE = re.compile(
    rf"(?P<who>.+?) (?P<verb>is|are) (?P<loc>{LOC})(?: from here)?(?=\s*(?:,|\.|$|and\s))",
    re.I,
)
VISION = re.compile(r"the limit of your vision is (?P<loc>.+?) from here", re.I)

SKIP_WORDS = (
    "wizard", "witch", "watch", "guard", "priest", "shopkeeper", "shop owner",
    "shop keeper", "storekeeper", "store keeper", "store owner", "assassin",
    "hatchett", "pious", "believing", "preacher", "old lady", "old ladies",
    "old woman", "old women", "lamp", "signpost", "troll", "warrior",
    "weapon master", "seafarer", "sailor", "skipper", "captain", "deckhand",
    "helmsman", "brat", "child", "urchin", "haplo", "player",
)
PEST = re.compile(
    r"\b(?:rats?|cats?|crows?|pigeons?|cockroach(?:es)?|frogs?|dogs?)\b",
    re.I,
)
BAD_ROOMS = (
    "blood alley is an important",
    "main bar of the mended drum",
    "quaint store on filigree street",
    "unseen university",
    "watch house",
    "inside the stall",
    "you are inside a stall",
    "large leatherworking tent",
    "this shop has seen better days",
)

# A skipped encounter is (name, coordinate). The same kind of NPC seen
# somewhere else is a separate target and can still be considered.
skipped_names: set[tuple[str, tuple[int, int]]] = set()


def remember_skip(name: str, where=None) -> None:
    if where is None:
        where = tuple(position)
    skipped_names.add((name.lower(), tuple(where)))
kills: list[str] = []
visited_rooms: list[str] = []
tried_extents: set[tuple[str, tuple[str, ...]]] = set()

VEC = {
    "north": (0, 1), "south": (0, -1), "east": (1, 0), "west": (-1, 0),
    "northeast": (1, 1), "northwest": (-1, 1),
    "southeast": (1, -1), "southwest": (-1, -1),
}
BACK = {
    "north": "south", "south": "north", "east": "west", "west": "east",
    "northeast": "southwest", "southwest": "northeast",
    "northwest": "southeast", "southeast": "northwest",
}
position = [0, 0]
visited_positions: set[tuple[int, int]] = {(0, 0)}
scanned_positions: set[tuple[int, int]] = set()
last_step = ""
trail: list[tuple[int, int]] = [(0, 0)]
going_to_store = False


def record_location(text: str, direction: str = "") -> None:
    try:
        name = locations.record_current(text, direction)
    except Exception as err:
        print(f"FAULT could not record location: {err}")
        return
    if name:
        print(f"  recorded location: {name[:140]}")


def reverses(steps) -> bool:
    """True when the first step returns to the position we just left."""
    if not steps or len(trail) < 2:
        return False
    if last_step and steps[0] == BACK.get(last_step):
        return True
    return offset_of((steps[0],)) == trail[-2]


def offset_of(steps) -> tuple[int, int]:
    x, y = position
    for step in steps:
        dx, dy = VEC.get(step, (0, 0))
        x += dx
        y += dy
    return x, y


def note_step(step: str) -> None:
    global last_step
    dx, dy = VEC.get(step, (0, 0))
    position[0] += dx
    position[1] += dy
    visited_positions.add((position[0], position[1]))
    trail.append((position[0], position[1]))
    last_step = step


def plain() -> str:
    with LOG.open("r", encoding="utf-8", errors="replace") as handle:
        return re.sub(r"\x1b\[[0-9;?]*[ -/]*[@-~]", "", handle.read())


def flat(text: str) -> str:
    return " ".join(text.split())


def send(cmd: str, timeout: float = 25, settle: float = 0.3) -> str:
    if cmd in ("loot", "sh", "shloot"):
        return h.plain(h.send(cmd, timeout=max(timeout, 30)))
    if h.is_room_look(cmd) and h.still_fighting(plain()[-30000:]):
        print("  skip look during combat")
        return ""
    before = len(plain())
    with h.CMDS.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(cmd + "\n")
    echo = ">> " + repr(cmd)
    deadline = time.time() + timeout
    while time.time() < deadline:
        new = plain()[before:]
        if echo in new:
            after = new.split(echo, 1)[1]
            low = after.lower()
            prompted = re.search(r"(?m)^>", after) is not None
            if cmd in h.DIRS:
                if "obvious exit" in low or any(
                    bad in low
                    for bad in (
                        "doesn't work", "try something else", "locked",
                        "what?", "can't go", "cannot go",
                    )
                ):
                    time.sleep(settle)
                    return plain()[before:]
            elif cmd in ("loot", "sh", "shloot") or cmd.startswith("clubiai"):
                if prompted:
                    time.sleep(1.5 if cmd == "loot" else 0.6)
                    return plain()[before:]
            elif prompted:
                time.sleep(settle)
                return plain()[before:]
        time.sleep(0.1)
    return plain()[before:]


def exits_in(text: str) -> list[str]:
    matches = list(re.finditer(
        r"There (?:is|are) (?:[a-z]+ )?obvious exits?: ([^.]+)\.",
        flat(text),
        re.I,
    ))
    if not matches:
        return []
    raw = matches[-1].group(1).lower().replace(" and ", ", ")
    found = []
    for part in raw.split(","):
        part = re.sub(r"[^a-z ]", "", part).strip()
        if part:
            found.append(part)
    return found


def split_people(who: str) -> list[tuple[str, int, bool]]:
    who = who.strip().strip(".").replace(",", " and ")
    who = re.sub(r"\bblack and white\b", "blackwhite", who, flags=re.I)
    people = []
    for part in re.split(r"\band\b", who, flags=re.I):
        raw = part.strip()
        if not raw:
            continue
        count = 1
        low = raw.lower()
        for word, number in NUMS.items():
            if low.startswith(word + " "):
                count = number
                raw = raw[len(word):].strip()
                low = raw.lower()
                break
        article = bool(re.match(r"^(?:a|an)\s+", low))
        name = re.sub(r"^(?:a|an)\s+", "", raw, flags=re.I).strip()
        if name:
            people.append((name, count, article))
    return people


def path_steps(loc: str) -> list[str]:
    steps = []
    for count, direction in re.findall(rf"({NUM}) ({DIR})", loc, re.I):
        steps.extend([direction.lower()] * NUMS[count.lower()])
    return steps


def scan_body(text: str) -> str:
    body = flat(text)
    echo = body.rfind(">> 'map door text'")
    if echo >= 0:
        body = body[echo + len(">> 'map door text'"):]
    if ">" in body:
        body = body.split(">")[0]
    return body


def parse_map(text: str):
    body = scan_body(text)
    body = re.sub(
        r"(?:and )?the limit of your vision is .*? from here",
        "",
        body,
        flags=re.I,
    )
    body = re.sub(r"\s*,\s*,", ",", body)
    body = re.sub(
        r"(?:^|(?<=[.>]))\s*[^.>]*\b(?:moves|leaves|arrives|walks by)\b[^.>]*\.",
        " ",
        body,
        flags=re.I,
    )
    groups: dict[tuple[str, ...], list[tuple[str, int, bool]]] = {}
    for match in CLAUSE.finditer(body):
        who = match.group("who").strip()
        if "limit of your vision" in who.lower():
            continue
        who = re.split(r"(?<=\.)\s+", who)[-1]
        steps = tuple(path_steps(match.group("loc")))
        groups.setdefault(steps, []).extend(split_people(who))
    return groups


def vision_limits(text: str) -> list[tuple[str, ...]]:
    body = scan_body(text)
    limits = []
    for match in VISION.finditer(body):
        steps = tuple(path_steps(match.group("loc").replace(",", " and ")))
        if steps and steps not in limits:
            limits.append(steps)
    limits.sort(key=lambda steps: (-len(steps), path_key(steps)))
    return limits


def room_key() -> str:
    room = flat(h.latest_room(plain()))
    room = re.sub(r"\s+", " ", room)
    exits = list(re.finditer(r"obvious exits?: ([^.]+)\.", room, re.I))
    cut = exits[-1].start() if exits else len(room)
    desc = room[:cut]
    # Keep the descriptive sentences, dropping map glyphs.
    desc = re.sub(r"[^A-Za-z0-9'.,;: -]", " ", desc)
    desc = " ".join(desc.split())
    return desc[-220:].lower()


def skip_reason(name: str, article: bool, where=None) -> str:
    low = name.lower()
    if not article:
        return "named"
    if PEST.search(low):
        return "trash"
    for word in SKIP_WORDS:
        if re.search(rf"\b{re.escape(word)}", low):
            return word
    if where is None:
        where = tuple(position)
    if (low, tuple(where)) in skipped_names:
        return "already skipped"
    return ""


def candidates(groups):
    found = []
    for steps, people in groups.items():
        real = []
        invalid = ""
        for name, count, article in people:
            if PEST.search(name):
                continue
            reason = skip_reason(name, article, offset_of(steps))
            if count > 1:
                invalid = f"group of {name}"
            if reason:
                invalid = f"{name}: {reason}"
            real.append(name)
        if len(real) != 1 or invalid:
            continue
        found.append((len(steps), steps, real[0]))
    found.sort(key=lambda item: (item[0], path_key(item[1]), item[2].lower()))
    return found


def arrested(text: str) -> bool:
    low = text.lower()
    return "under arrest" in low or "handcuff" in low or "placing you, barleyfold" in low


def hp_low() -> bool:
    pair = h.hp_pair(plain()[-6000:])
    if not pair:
        return False
    return pair[0] * 10 < pair[1] * 3


def move_path(steps, allow_store: bool = False) -> bool:
    for index, step in enumerate(steps):
        if step in ("up", "down", "enter stall"):
            print(f"  refuse {step}")
            return False
        room = h.latest_room(plain())
        exits = exits_in(room)
        if not exits:
            looked = send("look")
            exits = exits_in(looked)
        if step not in exits:
            print(f"  {step} is not a printed exit: {exits}")
            return False
        chunk = send(step)
        low = flat(chunk).lower()
        print(f"  move {step}: exits {exits_in(chunk)}")
        if arrested(chunk):
            print("FAULT arrest")
            raise SystemExit(3)
        if "obvious exit" not in low:
            print("  movement failed", flat(chunk)[-200:])
            return False
        note_step(step)
        record_location(chunk, step)
        arrived_room = locations.current_room(plain()) or {"brief": "", "exits": ""}
        final_store = allow_store and index == len(steps) - 1 and locations.is_store(arrived_room)
        if not final_store and (any(bad in low for bad in BAD_ROOMS) or h.in_shop(chunk)):
            print("  forbidden room reached; stepping back")
            back = BACK.get(step)
            if back and back in exits_in(chunk):
                returned = send(back)
                if "obvious exit" in flat(returned).lower():
                    note_step(back)
                    record_location(returned, back)
            return False
    return True


def last_room_text() -> str:
    text = plain()
    at = text.lower().rfind("obvious exit")
    if at < 0:
        return ""
    start = text.rfind(">> ", 0, at)
    return text[start if start >= 0 else max(0, at - 2500): at + 1500]


def living_in_room(room: str) -> list[str]:
    """People in the room, with later kills, burials, arrivals, and departures applied."""
    people = list(h.beings(room))
    tail = h.after_exits(room)
    for line in tail.splitlines():
        stripped = re.sub(r"^>\s*", "", line.strip())
        killed = re.match(r"^You kill (?:the |a |an )?(.+?)\.?$", stripped, re.I)
        buried = re.search(r"\bbury the corpse of (?:a |an |the )?(.+?)(?: and |\.|$)", stripped, re.I)
        arrived = re.match(r"^(.+?)\s+arrives? from\b", stripped, re.I)
        departed = []
        import spectator
        found_departure = spectator.departure_names(stripped)
        if found_departure:
            departed = found_departure
        gone = ""
        if killed:
            gone = killed.group(1)
        elif buried:
            gone = buried.group(1)
        if departed:
            for gone in departed:
                gone_low = h.clean_being(gone).lower()
                for index, person in enumerate(people):
                    if (
                        person.lower() == gone_low
                        or gone_low in person.lower()
                        or person.lower() in gone_low
                    ):
                        del people[index]
                        break
            continue
        if gone:
            gone_low = h.clean_being(gone).lower()
            people = [
                person for person in people
                if person.lower() != gone_low
                and gone_low not in person.lower()
                and person.lower() not in gone_low
            ]
            continue
        if arrived:
            name = h.clean_being(arrived.group(1))
            if name and name.lower() not in [person.lower() for person in people]:
                people.append(name)
    return people


def current_room_candidate() -> str:
    room = last_room_text()
    if not room:
        return ""
    if h.watchman_present(room):
        return ""
    present = living_in_room(room)
    real = []
    for person in present:
        if PEST.search(person) or "corpse" in person.lower():
            continue
        if person not in real:
            real.append(person)
    if len(real) != 1:
        return ""
    full = real[0]
    if h.named_character(full, room):
        return ""
    if skip_reason(full, True, tuple(position)):
        return ""
    return full


def retreat_three() -> None:
    print("  moving three rooms away; weapons stay out")
    for _ in range(3):
        exits = [e for e in exits_in(last_room_text()) if e in VEC]
        if not exits:
            break
        choices = [e for e in exits if e != BACK.get(last_step)] or exits
        forward = [e for e in choices if offset_of((e,)) not in visited_positions]
        step = (forward or choices)[0]
        chunk = send(step)
        if "obvious exit" not in flat(chunk).lower():
            break
        note_step(step)
        print(f"  retreat {step}")


def engage(name: str) -> str:
    looked = send("look")
    if arrested(looked):
        print("FAULT arrest")
        raise SystemExit(3)
    room = looked
    if h.watchman_present(room):
        print("  skip: watchman present")
        remember_skip(name)
        return "skip"
    low_room = flat(room).lower()
    if any(bad in low_room for bad in BAD_ROOMS) or not h.can_fight(room):
        print("  skip: not a street fight room")
        remember_skip(name)
        return "skip"
    present = h.beings(room)
    real = [p for p in present if not PEST.search(p)]
    print("  present:", ", ".join(present) if present else "(none)")
    match = [
        p for p in real
        if name.lower() == p.lower()
        or name.lower().endswith(p.lower())
        or p.lower() in name.lower()
    ]
    if len(real) != 1 or not match:
        print(f"  skip: {name} is not a lone target here")
        # A target that has walked away, or a name the room text did not
        # match, has not been considered. Leave the name available elsewhere.
        if match or any(name.lower() in p.lower() or p.lower() in name.lower() for p in real):
            remember_skip(name)
        return "skip"
    full = real[0]
    if h.named_character(full, room):
        print(f"  skip named {full}")
        remember_skip(name)
        return "skip"
    reason = skip_reason(full, True)
    if reason:
        print(f"  skip {full}: {reason}")
        remember_skip(name)
        return "skip"
    if hp_low():
        print("  skip: HP under 30%")
        return "lowhp"
    idword = full.split()[-1].lower().strip(".")
    considered = send(f"consider {idword}")
    print("  consider:", flat(considered)[-220:])
    if arrested(considered):
        print("FAULT arrest")
        raise SystemExit(3)
    if not h.consider_ok(considered):
        print(f"  skip {full}: consider is not weaker or easy")
        if "cannot find any living thing" not in considered.lower():
            remember_skip(name)
            remember_skip(full)
        return "skip"
    started_at = len(plain())
    chunk = send(f"clubiai {idword}", timeout=30)
    print("  clubiai:", flat(chunk)[-300:])
    low = chunk.lower()
    if "you cannot attack" in low or "cannot find any living" in low:
        send("sh")
        if "cannot find any living" not in low:
            remember_skip(name)
        return "skip"
    if not h.iai_started(chunk) and "you kill" not in low:
        send("sh")
        remember_skip(name)
        return "skip"
    if "you kill" not in low:
        result = h.wait_kill(idword, plain()[started_at:])
        if result == "BAIL":
            print("  HP under 30%, leaving fight")
            retreat_three()
            return "bail"
        if "your feet run away" in str(result).lower():
            print("  fled; weapons stay out")
            return "fled"
    fight_text = plain()[started_at:].lower()
    if "you kill" not in fight_text and "corpse of" not in fight_text:
        print("  fight ended without a kill")
        if not h.still_fighting(plain()):
            send("sh")
        remember_skip(name)
        return "skip"
    if arrested(plain()[started_at:]):
        print("FAULT arrest")
        raise SystemExit(3)
    send("sh", timeout=20)
    send("loot", timeout=45)
    time.sleep(1.0)
    loot_text = plain()
    marker = loot_text.rfind(">> 'loot'")
    print("  loot:", flat(loot_text[marker:])[-900:])
    kills.append(full)
    silver = re.findall(r"you get [^.\n]*silver[^.\n]*", loot_text[marker:].lower())
    if silver:
        print("  SILVER:", "; ".join(silver))
    return "killed"


def burden_now():
    listing = send("inv", timeout=25)
    burden = locations.burden_percent(listing)
    if burden is None:
        burden = locations.burden_percent(plain())
    print(f"  burden: {burden}%" if burden is not None else "  burden: unknown")
    return burden


def same_room(expected, actual) -> bool:
    if expected is None or actual is None:
        return True
    return expected == actual


def sell_at_store() -> bool:
    """Go to the nearest general store, hunting targets met on the way, and sell loot."""
    global going_to_store
    going_to_store = True
    print("  burden over 40%: hunting to nearest general store")
    for _ in range(4):
        path, store, expected = locations.route_to_store()
        if path is None:
            print("FAULT no walked route to a general store")
            going_to_store = False
            return False
        print(f"  route to {store[:100]}: {' '.join(path) or 'already there'} ({len(path)} steps)")
        mismatch = False
        for step, dest in zip(path, expected):
            local = current_room_candidate()
            room_now = locations.current_room(plain())
            inside = bool(room_now and locations.is_store(room_now))
            if local and not inside and not hp_low():
                print(f"  target on the way to the store: {local}")
                result = engage(local)
                print(f"  result: {result}")
                if result in ("bail", "fled", "lowhp"):
                    print("FAULT low health or fled")
                    going_to_store = False
                    return False
            final = step == path[-1] and dest == expected[-1]
            if not move_path((step,), allow_store=locations.is_store(dest)):
                print(f"FAULT could not move {step} toward general store")
                going_to_store = False
                return False
            arrived = locations.current_room(plain())
            if arrived and not same_room(dest, locations.room_key(arrived)):
                print(
                    f"  arrived somewhere else after {step}: "
                    f"{locations.location_name(arrived)[:100]}"
                )
                mismatch = True
                break
            if final:
                break
        if not mismatch:
            break
    else:
        print("FAULT route to general store did not match the rooms reached")
        going_to_store = False
        return False
    room_now = locations.current_room(plain())
    if not room_now or not locations.is_store(room_now):
        print("FAULT did not reach a general store")
        going_to_store = False
        return False
    print("  selling loot at general store")
    h.sell_stacks()
    h.stow_shrapnel()
    burden = burden_now()
    print("SOLD")
    going_to_store = False
    if burden is not None and burden > 40:
        print(f"  burden still {burden}% after selling")
    return True


def maybe_sell() -> bool:
    burden = burden_now()
    if burden is not None and burden > 40:
        return sell_at_store()
    return True


def main():
    RUNLOG.write_text("", encoding="utf-8")
    PIDFILE.write_text(str(os.getpid()), encoding="utf-8")
    print("AREA HUNT deterministic")
    record_location(plain())
    if not maybe_sell():
        print("\nKILLS: none")
        return
    rounds = 0
    relocations = 0
    while rounds < 30:
        rounds += 1
        scan = send("map door text", timeout=25)
        print(f"\n=== area scan {rounds} ===")
        print(flat(scan_body(scan))[:1500])
        if arrested(scan):
            print("FAULT arrest")
            raise SystemExit(3)
        groups = parse_map(scan)
        for steps, people in groups.items():
            desc = ", ".join(
                (f"{count} " if count > 1 else "") + name for name, count, _ in people
            )
            print(f"  seen {' '.join(steps) or 'here'}: {desc}")
        found = candidates(groups)
        local = current_room_candidate()
        if local and not any(not steps and name.lower() == local.lower() for _, steps, name in found):
            found.insert(0, (0, (), local))
            print(f"  current room has lone target: {local}")
        here = room_key()
        here_pos = (position[0], position[1])
        scanned_positions.add(here_pos)
        if here not in visited_rooms:
            visited_rooms.append(here)
        record_location(plain())
        if not found:
            limits = vision_limits(scan)
            print("  vision limits:", [" ".join(steps) for steps in limits] or "none")
            choice = None
            for steps in limits:
                if (here, steps) in tried_extents:
                    continue
                dest = offset_of(steps)
                if dest in scanned_positions or dest in visited_positions:
                    print(f"  skip vision extent {' '.join(steps)}: already visited")
                    tried_extents.add((here, steps))
                    continue
                if reverses(steps):
                    print(f"  skip vision extent {' '.join(steps)}: reverses route")
                    tried_extents.add((here, steps))
                    continue
                choice = steps
                break
            if choice is None or relocations >= 12:
                print("No valid candidate, and no untried vision extent remains.")
                break
            tried_extents.add((here, choice))
            relocations += 1
            print(f"No valid target. Moving to vision extent: {' '.join(choice)}")
            if not move_path(choice):
                print(f"FAULT could not reach vision extent {' '.join(choice)}")
                break
            print("  reached:", room_key()[:180])
            continue
        _, steps, name = found[0]
        print(f"CANDIDATE {name} at {' '.join(steps) or 'here'}")
        if steps and not move_path(steps):
            print(f"FAULT could not reach {name} at {' '.join(steps)}")
            break
        result = engage(name)
        print(f"  result: {result}")
        if result in ("bail", "fled", "lowhp"):
            print("FAULT low health or fled")
            break
        if result == "killed" and not maybe_sell():
            break
    print("\nKILLS:", ", ".join(kills) if kills else "none")
    print("LOCATION:", room_key()[:220])
    if not any(line.startswith("FAULT") for line in RUNLOG.read_text(encoding="utf-8").splitlines()):
        print("DONE")


if __name__ == "__main__":
    main()
