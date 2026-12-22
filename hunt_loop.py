"""Fixed-route hunt. One command at a time via cmds.txt. No model calls."""
import re
import sys
import time
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CMDS = ROOT / "cmds.txt"
OUT = ROOT / "play-console.txt"

# Lobby northeast door to the Queen Shelox corner. South of that corner is the shop.
# The east-then-west stretch repeats rooms. A hunt plan may repeat only its start, as the end.
# Shed southeast, post office southwest, Fools' Guild west, and All Jolson's east are not on this list.
TO_SHOP = [
    "northeast", "southeast", "southwest",
    "west", "west", "west", "northwest", "northwest", "north",
    "northwest", "north", "northwest",
    "northeast", "northeast", "northeast", "east", "east",
    "west", "west", "west", "southwest", "southwest", "west", "southwest", "west", "west",
]
# Out and back on the same Short Street rooms. Not a valid hunt plan: those rooms repeat.
DRUM_LOOP = (
    ["west", "west", "west"]
    + ["south"] * 12
    + ["north"] * 12
    + ["east", "east", "east"]
)
TO_TRAINER = [
    "east", "east", "northeast", "east", "northeast", "northeast",
    "east", "east", "east", "west", "west",
    "southwest", "southwest", "southwest",
    "southeast", "south", "southeast", "south", "southeast", "southeast",
    "east", "east", "east", "northeast", "northwest", "southwest",
]
SKILLS = [
    "adventuring.health",
    "fighting.melee.sword",
    "fighting.defence.dodging",
    "fighting.defence.parrying",
    "fighting.special.weapon",
    "fighting.special.tactics",
]
DIRS = [
    "northeast", "northwest", "southeast", "southwest",
    "north", "south", "east", "west", "up", "down",
]
# Hard skips only. An easy or weaker consider is a fight even for a troll,
# child, thief, mercenary, hawker, or gnoll.
HARD = (
    "wizard", "witch", "watch", "guard", "priest",
    "shopkeeper", "shop owner", "shop keeper",
    "storekeeper", "store keeper", "store owner",
    "assassin", "hatchett", "robert",
    "pious", "believing", "preacher", "detritus",
    "old lady", "old ladies", "old woman", "old women",
    "lamp", "signpost",
)
KEEP = (
    "short sword", "knobbly mace", "metal helm", "suede", "dark cloak", "sabre",
    "wooden bracelet", "scabbard", "backpack", "hauberk", "torch",
    "creator collector", "slip of paper", "turquoise",
)
SELL_KIND = (
    "shirt", "skirt", "trouser", "dress", "gown", "tunic", "boot", "shoe",
    "jacket", "coat", "hat", "cap", "glove", "sock", "belt", "sash", "sandal",
    "necklace", "ring", "jewel", "medallion", "earring", "amulet", "pendant",
    "knife", "dagger", "chain", "robe", "vest", "breeches", "hose",
    "jumper", "cutlass", "sabre", "pouch", "pipe",
)
FLOOR_SKIP = (
    "lamp", "lantern", "sign", "poster", "fixture", "notice", "board",
    "standing", "gibbet", "pole", "barrel", "fountain", "arch",
    "yellow bottle",
    "brass ring", "plain white shirt", "hole-ridden", "scuffed leather",
    "soft leather shoe", "hard leather boot",
    "horned dwarfish", "leather jerkin", "boxer shorts", "chamois",
    "leather breeches", "standard screwdriver",
)
# Never worth offering again. A full shop is not in this list.
REFUSAL = (
    "not worth enough", "no value", "not worth", "you're wearing", "you are wearing",
    "can not be sold", "cannot be sold", "it's stolen", "it is stolen",
)
FULL = ("shop is full", "shop full", "full up")


def status(msg: str) -> None:
    print(msg, flush=True)


def console() -> str:
    if not OUT.exists():
        return ""
    return OUT.read_text(encoding="utf-8", errors="replace")


def pager_open(text: str) -> bool:
    """True while a Discworld pager is waiting for return."""
    low = text.lower()
    at = low.rfind("return to continue")
    if at < 0:
        return False
    return not re.search(r"(?m)^>", text[at:])


def is_room_look(cmd: str) -> bool:
    return cmd.strip().lower() in ("look", "l")


def send(cmd: str, timeout: float = 40) -> str:
    """Append one command. A queued prompt is not the result."""
    mark = len(console())
    if is_room_look(cmd) and still_fighting(console()[-30000:]):
        status("skip look during combat")
        return console()[mark:]
    with CMDS.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(cmd + "\n")
    deadline = time.time() + timeout
    chunk = ""
    while time.time() < deadline:
        text = console()
        if len(text) < mark:
            mark = 0
        chunk = text[mark:]
        token = f">> {cmd!r}"
        if token not in chunk:
            time.sleep(0.2)
            continue
        after = plain(chunk.split(token, 1)[1])
        low = after.lower()
        queued = low.rfind("queued command")
        arrived = low.rfind("obvious exit")
        if pager_open(after):
            time.sleep(0.3)
            continue
        if cmd in DIRS and arrived >= 0 and arrived > queued:
            time.sleep(0.4)
            status(cmd)
            return console()[mark:]
        if cmd in DIRS and ("locked" in low or "can't go" in low or "cannot go" in low or "doesn't work" in low or "what?" in low or "try something else" in low):
            halt(f"blocked {cmd}")
        if cmd in DIRS and arrived < 0 and "can't" not in low and "cannot" not in low and "what?" not in low and "doesn't work" not in low and "try something else" not in low:
            time.sleep(0.3)
            continue
        # A look queued behind loot prints a prompt before the room text.
        if cmd == "look":
            if arrived >= 0 and arrived > queued:
                time.sleep(0.4)
                status(cmd)
                return console()[mark:]
            time.sleep(0.3)
            continue
        # Shoe chatter keeps printing after the prompt. A prompt already seen is enough.
        if not re.search(r"(?m)^>", after):
            time.sleep(0.2)
            continue
        prompt_at = max(after.rfind("\n>"), 0 if after.startswith(">") else -1)
        # Alias steps print Queued command before the later step finishes.
        if queued >= 0 and queued > prompt_at:
            time.sleep(0.2)
            continue
        if cmd in ("loot", "sellloot", "sh", "shloot") or ";" in cmd:
            before = len(console())
            time.sleep(2.5)
            if len(console()) != before:
                continue
        else:
            time.sleep(0.4)
        status(cmd)
        return console()[mark:]
    if cmd in DIRS and "obvious exit" in plain(console()[mark:]).lower():
        status(cmd)
        return console()[mark:]
    status(f"WAIT {cmd}")
    if cmd in DIRS:
        halt(f"no room after {cmd}")
    return chunk


def since_move(text: str) -> str:
    """Log after the latest movement echo."""
    last = -1
    for step in DIRS:
        token = f">> {step!r}"
        at = text.rfind(token)
        if at > last:
            last = at
    return text[last:] if last >= 0 else text


def close_fight() -> None:
    """Mark the current fight over when the opponent left without a kill line."""
    global _fight_closed_at
    _fight_closed_at = len(console())


def still_fighting(text: str) -> bool:
    low = text.lower()
    if _fight_closed_at and len(text) >= _fight_closed_at:
        after = text[_fight_closed_at:].lower()
        prepare = after.rfind("you prepare")
        while prepare >= 0 and after.startswith("you prepare to shout", prepare):
            prepare = after.rfind("you prepare", 0, prepare)
        if "hp:" not in after and prepare < 0:
            return False
    kill_at = max(
        low.rfind("you kill"),
        low.rfind("you stop hunting"),
        low.rfind("your feet run away"),
        low.rfind("cannot find any living"),
    )
    # "You prepare to shout" is the warcry, not a fight. A failed iai after
    # that line used to leave the fight watcher drawing the sabre forever.
    prepare = low.rfind("you prepare")
    while prepare >= 0 and low.startswith("you prepare to shout", prepare):
        prepare = low.rfind("you prepare", 0, prepare)
    busy = max(low.rfind("hp:"), prepare)
    if busy < 0 or busy <= kill_at:
        return False
    # An old Hp line stays in the log after the fight. A later move, look, or
    # sheathe with no newer Hp line means that fight is over.
    later = max(
        low.rfind(">> 'look'"),
        low.rfind(">> 'sheathe"),
        *(low.rfind(f">> '{step}'") for step in DIRS),
    )
    return later < busy


def last_echo_at(text: str) -> int:
    """Last real command echo. Pager blanks are echoed as >> ''."""
    cut = text.rfind(">> ")
    while cut >= 0:
        newline = text.find("\n", cut)
        line = text[cut:] if newline < 0 else text[cut:newline]
        if line.strip() not in (">> ''", '>> ""'):
            return cut
        cut = text.rfind(">> ", 0, cut)
    return -1


def latest_room(text: str) -> str:
    """Current room only. Discworld output rarely has a blank line before the exits."""
    low = text.lower()
    cut = last_echo_at(text)
    boot = low.rfind("booted out")
    if boot > cut:
        newline = text.find("\n", boot)
        text = text[newline + 1 :] if newline >= 0 else text
    elif cut >= 0:
        newline = text.find("\n", cut)
        text = text[newline + 1 :] if newline >= 0 else text
    if "obvious exit" in text.lower():
        return text
    at = text.lower().rfind("obvious exit")
    if at < 0:
        return text[-2500:]
    start = text.rfind("\n\n", 0, at)
    if start >= 0 and at - start < 2500:
        return text[start:]
    return text[max(0, at - 1800) :]


def exits_of(room: str) -> list[str]:
    room = plain(room)
    low = room.lower()
    at = low.rfind("obvious exit")
    if at < 0:
        return []
    blob = " ".join(room[at:].splitlines()[:5]).lower()
    blob = blob.split(">")[0]
    blob = blob.replace(" and ", ", ")
    found = []
    for direction in DIRS:
        if re.search(rf"\b{direction}\b", blob):
            found.append(direction)
    return found


def halt(why: str) -> None:
    status(f"HALT {why}")
    raise SystemExit(2)


_spec_at = 0
_spec_stop = False
_spec_i = 0
# Both hands are weapons. Skip berserk and charge. Beat needs an armed foe, so it stays out.
# Fight opener: draw the club into the left hand, warcry, then iai with the sabre.
# Then the 10-command special rotation: feint, crush, impale, behead,
# smash, slice, pierce, riposte, shove, trip.
# A hard failure drops that special for the rest of the session.
ROTATE = (
    "feint {id} with sabre",
    "crush {id} at {zone} with club",
    "impale {id} at {zone} with sabre",
    "behead {id} with sabre",
    "smash {id} with club",
    "slice {id} with sabre",
    "pierce {id} with sabre",
    "riposte {id} with sabre",
    "shove {id}",
    "trip {id}",
)
SPECIAL_GP = {
    "feint": 15,
    "crush": 45,
    "impale": 45,
    "behead": 45,
    "smash": 35,
    "slice": 35,
    "pierce": 35,
    "riposte": 25,
    "shove": 30,
    "trip": 30,
}
CRUSH_ZONES = ("skull", "ribs", "kneecaps")
IMPALE_ZONES = ("guts", "head", "back")
_crush_i = 0
_impale_i = 0
_dropped: set[str] = set()
FAIL = (
    "cannot be used",
    "need at least one hand",
    "free hand",
    "don't know",
    "do not know",
    "what?",
    "try something else",
    "see syntax",
    "no way",
    "not able",
    "you can't",
    "you cannot",
    "doesn't work",
)
_fight_closed_at = 0
# Kicklebury, north of the Tenth Egg junction, to Sergeant Bacchus.
# The script stops if a step is not on the obvious-exits line.
FROM_KICKLEBURY = [
    "north",
    "northeast",
    "north",
    "northeast",
    "north",
    "east",
    "east",
    "southeast",
    "east",
    "east",
    "southeast",
    "east",
    "east",
    "east",
    "east",
    "east",
    "east",
    "east",
    "east",
    "east",
    "northeast",
    "east",
    "east",
    "east",
    "east",
    "east",
    "northeast",
    "east",
    "east",
    "northeast",
    "east",
    "east",
    "northeast",
    "northwest",
    "northwest",
    "northwest",
    "southwest",
    "southwest",
    "northwest",
]


def shake_follower(chunk: str) -> None:
    """Leave the wimpy room before sheathe, sip, or look.

    The log shows the fighter arrive from the flee exit while weapons are
    being sheathed. One more move makes that arrival an empty room. Do not
    take the exit they are arriving from.
    """
    low = chunk.lower()
    at = low.rfind("your feet run away")
    if at < 0:
        return
    room = latest_room(chunk[:at] + chunk[at:])
    found = exits_of(room)
    tail = low[at:]
    arrived = ""
    match = re.search(r"arrives from the ([a-z]+)", tail)
    if match:
        arrived = match.group(1)
    choices = [step for step in found if step != arrived] or found
    if not choices:
        status("flee but no exit")
        return
    step = choices[0]
    status(f"shake {step}")
    moved = send(step)
    again = moved.lower()
    follow = re.search(r"arrives from the ([a-z]+)", again)
    if not follow and "your feet run away" not in again:
        return
    came = follow.group(1) if follow else BACK.get(step, "")
    found = exits_of(moved)
    nxt = [item for item in found if item != came and item != BACK.get(step, "")] or [
        item for item in found if item != came
    ]
    if not nxt:
        return
    status(f"shake {nxt[0]}")
    send(nxt[0])


def wait_kill(idword: str, started: str) -> str:
    """Stay until the fight ends. A timeout is not a move."""
    global _spec_at, _spec_stop, _spec_i
    _spec_at = 0
    _spec_stop = False
    _spec_i = 0
    mark = len(console()) - len(started)
    if mark < 0:
        mark = 0
    last_len = len(console())
    last_change = time.time()
    looked_stall = False
    while True:
        text = console()
        if len(text) != last_len:
            last_len = len(text)
            last_change = time.time()
            looked_stall = False
        chunk = text[mark:]
        low = chunk.lower()
        if "your feet run away" in low:
            status(f"fled {idword}")
            shake_follower(chunk)
            return chunk
        pair = hp_pair(text[-5000:])
        if pair and pair[0] * 10 < pair[1] * 3:
            status(f"hp under 30 {pair[0]}/{pair[1]}")
            return "BAIL"
        if "you kill" in low:
            status(f"killed {idword}")
            return chunk
        if still_fighting(chunk):
            draw_for_combat()
            maybe_sip(text)
            try_special(idword, low)
            # Do not look during combat. A look is treated as the end of the fight.
            time.sleep(0.4)
            continue
        time.sleep(1.5)
        text = console()
        chunk = text[mark:]
        low = chunk.lower()
        if "you kill" in low:
            status(f"killed {idword}")
            return chunk
        if still_fighting(chunk):
            continue
        status(f"ended {idword}")
        return chunk


_sip_armed = True


def hp_pair(text: str) -> tuple[int, int] | None:
    hits = list(re.finditer(r"hp:\s*(\d+)\s*\((\d+)\)", text.lower()))
    if not hits:
        return None
    return int(hits[-1].group(1)), int(hits[-1].group(2))


def last_move() -> str:
    """Latest compass move echoed in the console."""
    text = plain(console()).lower()
    last = -1
    found = ""
    for step in DIRS:
        at = text.rfind(f">> '{step}'")
        if at > last:
            last = at
            found = step
    return found


def sip_until_clear() -> bool:
    """Sip until the drink lands. Combat can smash the waterskin away."""
    for _ in range(12):
        sipped = send("sip waterskin", timeout=15).lower()
        if "closed" in sipped:
            send("open waterskin")
            continue
        if "prevent" in sipped or "smash" in sipped or "away from your mouth" in sipped:
            status("sip prevented")
            continue
        if "what?" in sipped or "cannot find" in sipped or "no match" in sipped:
            sipped = send("sip from waterskin", timeout=15).lower()
            if "prevent" in sipped or "smash" in sipped or "away from your mouth" in sipped:
                status("sip prevented")
                continue
        return True
    return False


def maybe_sip(text: str) -> None:
    """Step back one room, sip, then return to the fight.

    The waterskin stays worn. Do not get a tea bottle from the backpack.
    """
    global _sip_armed
    pair = hp_pair(text[-5000:])
    if not pair:
        return
    cur, full = pair
    # Sip when hit points fall below 60%.
    if cur * 5 >= full * 3:
        _sip_armed = True
        return
    if not _sip_armed:
        return
    status(f"sip hp {cur}/{full}")
    came = last_move()
    back = BACK.get(came, "")
    room = latest_room(console())
    retreated = False
    if back and back in exits_of(room):
        send(back, timeout=20)
        retreated = True
        status(f"sip back {back}")
    landed = sip_until_clear()
    if retreated and came and came in exits_of(latest_room(console())):
        send(came, timeout=20)
        status(f"sip return {came}")
    if landed:
        _sip_armed = False


def _not_fighting_target(result: str, idword: str) -> bool:
    """True when this command was refused because we are not fighting idword."""
    for match in re.finditer(r"not fighting", result):
        if idword in result[match.start(): match.start() + 48]:
            return True
    return False


def try_special(idword: str, low: str = "") -> None:
    """Cycle the special rotation when guild points cover the next command."""
    global _spec_at, _spec_stop, _spec_i, _crush_i, _impale_i
    if _spec_stop:
        return
    # "not fighting her" is a miss on someone else still in the fight log.
    # Only a wimpy flee in this fight stops the rotation before the next send.
    if "your feet run away" in low or "your feet run away" in console()[-4000:].lower():
        _spec_stop = True
        return
    # _spec_at is an index in the whole console. A sliding tail makes a newer
    # Gp line look older, so the rotation stopped after the first specials.
    text = console()
    start = _spec_at if 0 <= _spec_at <= len(text) else 0
    hits = list(re.finditer(r"gp:\s*(\d+)", text[start:].lower()))
    if not hits or (start and hits[-1].start() == 0):
        return
    gp = int(hits[-1].group(1))
    live = [cmd for cmd in ROTATE if cmd not in _dropped]
    if not live:
        return
    template = live[_spec_i % len(live)]
    verb = template.split()[0]
    if gp < SPECIAL_GP.get(verb, 15):
        return
    _spec_at = start + hits[-1].start()
    _spec_i += 1
    zone = ""
    if verb == "crush":
        zone = CRUSH_ZONES[_crush_i % len(CRUSH_ZONES)]
        _crush_i += 1
    elif verb == "impale":
        zone = IMPALE_ZONES[_impale_i % len(IMPALE_ZONES)]
        _impale_i += 1
    result = send(template.format(id=idword, zone=zone), timeout=12).lower()
    if "your feet run away" in result or _not_fighting_target(result, idword):
        _spec_stop = True
        return
    # "You can't muster the energy" is low guild points, not a bad command.
    # "You cannot kick X because you are not fighting" is the wrong target.
    if (
        "muster" not in result
        and "not fighting" not in result
        and any(bad in result for bad in FAIL)
    ):
        _dropped.add(template)
        status("drop " + template.split()[0])


def consider_ok(text: str) -> bool:
    """Attack weaker and easy targets. Leave equal, tougher, and deadly."""
    low = plain(text).lower()
    if any(bad in low for bad in ("deadly", "stronger", "tougher", "equal", "pretty nasty", "don't even think")):
        return False
    return "weaker" in low or "easy" in low


def plain(text: str) -> str:
    return re.sub(r"\x1b\[[0-9;]*m", "", text)


def after_exits(room: str) -> str:
    """Lines after the latest exit list, before the next command."""
    text = plain(room)
    at = text.lower().rfind("obvious exit")
    if at < 0:
        return ""
    tail = text[at:]
    # The exit list can wrap onto the next line, and that continuation is
    # directions such as "southwest and northwest", not people.
    sentence_end = tail.find(".")
    if sentence_end >= 0:
        tail = tail[sentence_end + 1:]
    else:
        newline = tail.find("\n")
        tail = tail[newline + 1:] if newline >= 0 else ""
    tail = re.sub(r"^(?:\s|\d+;\d+m|\d+m)+", "", tail)
    cut = tail.find(">>")
    return tail[:cut] if cut >= 0 else tail


POSTURE = (
    "standing|sitting|lying|wandering|stumbling|walking|lurking|"
    "waiting|leaning|trudging|sneaking|fighting|perched|staring|"
    "capering|hopping|pottering|flying|ambling|zipping|weaving"
)
# Stop a name at its own is/are, so an unknown posture cannot glue
# that being onto the next one. A being starts the line or follows and/comma,
# so a posture tail such as "about" is not itself a name.
_BEING_NAME = r"(?:(?!\b(?:is|are)\b).)+?"
_BEING_AT = rf"(?:^|[,;] |\band )(?:[^A-Za-z]+)?({_BEING_NAME}) (?:is|are) (?:{POSTURE})\b"
# Scenery. Never consider, iai, or otherwise attack these.
NEVER_TARGET = ("it", "lamp", "signpost")
STREET_WORDS = (
    "street", "walk", "way", "avenue", "path", "road", "lane", "alley",
    "plaza", "square", "bridge", "junction", "parade", "broadway", "maul",
    "boardwalk", "cham", "sator", "filigree", "kicklebury", "turnwise",
    "widdershins", "soap",
)
OFF_STREET = (
    "classroom", "institute", "fish market", "fish markets", "marketplace",
    "shop", "store", "stall", "counter", "house", "foyer", "pagoda",
    "pub", "tavern", "vault", "cell", "courtyard", "bedroom", "forge",
    "smithy", "tent", "emporium", "temple", "guild", "watch house",
    "bank", "armoury", "training", "practice", "office", "corridor",
    "hallway", "landing", "kitchen", "restaurant", "eating house",
)
COUNTS = {
    "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}
PREY_ID = {
    "rats": "rat", "cats": "cat", "crows": "crow", "pigeons": "pigeon",
    "cockroaches": "cockroach", "dogs": "dog", "frogs": "frog",
}


def strip_map(name: str) -> str:
    """Drop leading map glyphs such as $ so 'A rat' is still an A/An being."""
    name = re.sub(r"^(?:[^A-Za-z]+|[xX](?=\s*[|/\\]))+", "", name).strip()
    return name


def clean_being(name: str) -> str:
    """Drop scenery clauses. A street lamp is never a living name."""
    name = strip_map(name)
    name = re.sub(r"\s+(?:is|are)\s+.*$", "", name, flags=re.I).strip()
    name = re.sub(r"\s+perched on (?:the )?(?:street )?lamp\b.*$", "", name, flags=re.I).strip()
    name = re.sub(r"^on (?:the )?(?:street )?lamp\b\s*", "", name, flags=re.I).strip()
    name = re.sub(r"^(?:a|an)\s+", "", name, flags=re.I).strip()
    low = name.lower().strip(".")
    if not name or low in NEVER_TARGET or low.endswith(" lamp") or low == "street lamp":
        return ""
    if re.search(r"\blamp\b", low) and not iai_prey(name):
        return ""
    if re.search(r"\bsignposts?\b", low):
        return ""
    return name


def beings(room: str) -> list[str]:
    """Every living name after the exit line, including groups."""
    blob = " ".join(after_exits(room).split())
    found = []
    for match in re.finditer(_BEING_AT, blob, re.I):
        clause = match.group(1).split(". ")[-1].strip()
        clause = re.sub(r"black and white", "blackwhite", clause, flags=re.I)
        clause = clause.replace(",", " and ")
        for part in re.split(r"\band\b", clause, flags=re.I):
            name = part.strip()
            if not name:
                continue
            count = 1
            low = name.lower()
            for word, number in COUNTS.items():
                if low.startswith(word + " "):
                    count = number
                    name = name[len(word):].strip()
                    break
            name = clean_being(name)
            if name:
                found.extend([name] * count)
    return found


def named_character(name: str, room: str = "") -> bool:
    """True when the room introduces this being by a proper name, not A/An."""
    here = room if room else latest_room(console())
    want = clean_being(name).lower()
    if not want:
        return False
    blob = " ".join(after_exits(here).split())
    for match in re.finditer(_BEING_AT, blob, re.I):
        clause = match.group(1).split(". ")[-1].strip()
        clause = re.sub(r"black and white", "blackwhite", clause, flags=re.I)
        clause = clause.replace(",", " and ")
        for part in re.split(r"\band\b", clause, flags=re.I):
            raw = strip_map(part.strip())
            if not raw:
                continue
            low = raw.lower()
            for word in COUNTS:
                if low.startswith(word + " "):
                    raw = raw[len(word):].strip()
                    low = raw.lower()
                    break
            cleaned = clean_being(raw)
            if cleaned.lower() != want:
                continue
            return not re.match(r"^(?:a|an)\s+", low)
    return False


def iai_prey(name: str) -> bool:
    """Rats, cats, crows, pigeons, cockroaches, frogs, and small dogs."""
    low = name.lower()
    if re.search(r"\b(?:rats?|cats?|crows?|pigeons?|cockroach(?:es)?|frogs?)\b", low):
        return True
    return bool(re.search(r"\bsmall\b", low) and re.search(r"\bdogs?\b", low))


def ignored_pest(name: str) -> bool:
    """Instant-kill pests. Leave them, and do not let them block a lone target."""
    low = name.lower()
    return bool(re.search(r"\b(?:rats?|cats?|crows?|pigeons?|cockroach(?:es)?|frogs?|dogs?)\b", low))


def fight_candidates(room: str) -> list[str]:
    """Non-pest NPCs. A count above one stays a group. A repeated line is one NPC."""
    kept = []
    blob = " ".join(after_exits(room).split())
    for match in re.finditer(_BEING_AT, blob, re.I):
        clause = match.group(1).split(". ")[-1].strip()
        clause = re.sub(r"black and white", "blackwhite", clause, flags=re.I)
        clause = clause.replace(",", " and ")
        for part in re.split(r"\band\b", clause, flags=re.I):
            name = part.strip()
            if not name:
                continue
            count = 1
            low = name.lower()
            for word, number in COUNTS.items():
                if low.startswith(word + " "):
                    count = number
                    name = name[len(word):].strip()
                    break
            name = clean_being(name)
            # "standing here and a cat" leaves a stray "here" between the two beings.
            if not name or name.lower() == "here" or ignored_pest(name):
                continue
            if count > 1:
                return []
            kept.append(name)
    uniq = []
    for name in kept:
        if name.lower() not in [item.lower() for item in uniq]:
            uniq.append(name)
    if len(uniq) != 1:
        return []
    return uniq


def watchman_present(room: str = "") -> bool:
    """True when a watchman is in the current room. Prey stays alive then."""
    here = room if room else latest_room(console())
    # A long console slice can still hold an earlier room. Keep only this room.
    if ">> " in here or len(here) > 4000:
        here = latest_room(here if ">> " in here else console())
    blob = " ".join(after_exits(here).split()).lower()
    if re.search(r"\bwatch(?:man|men)\b", blob):
        return True
    return any(re.search(r"\bwatch(?:man|men)\b", name.lower()) for name in beings(here))


def prey_id(name: str) -> str:
    low = name.lower()
    for word, ident in (
        ("cockroach", "cockroach"),
        ("pigeon", "pigeon"),
        ("crow", "crow"),
        ("rat", "rat"),
        ("cat", "cat"),
        ("frog", "frog"),
        ("dog", "dog"),
    ):
        if re.search(rf"\b{word}s?\b", low):
            return ident
    last = name.split()[-1].lower().strip(".")
    ident = PREY_ID.get(last, last)
    if ident in NEVER_TARGET:
        return ""
    return ident


def living_ids(room: str) -> list[str]:
    """Lone people after the exit line. The same line printed twice is one person."""
    found = []
    blob = " ".join(after_exits(room).split())
    for match in re.finditer(
        rf"(?:^|[,;] |\band )(?:[^A-Za-z]+)?(?:A|An)\s+({_BEING_NAME})\s+is\s+(?:{POSTURE})\b",
        blob,
        re.I,
    ):
        name = clean_being(match.group(1).strip())
        if not name or ignored_pest(name):
            continue
        if " and " in name.lower() or "," in name:
            return []
        if name.lower() not in [item.lower() for item in found]:
            found.append(name)
    if len(found) != 1:
        return []
    return [found[0]]


def floor_items(room: str) -> list[str]:
    """Items listed after the exit line only. One name, once."""
    text = plain(room)
    at = text.lower().rfind("obvious exit")
    if at < 0:
        return []
    tail = text[at:]
    cut = tail.find(">>")
    if cut >= 0:
        tail = tail[:cut]
    blob = " ".join(tail.splitlines())
    names = []
    patterns = (
        r"There (?:is|are) (?:a |an |some )?(.+?) here",
        r"(?:A |An |Some )(.+?) (?:is|are) on the ground",
    )
    for pattern in patterns:
        for match in re.finditer(pattern, blob, re.I):
            name = match.group(1).strip().rstrip(".")
            low = name.lower()
            if any(word in low for word in FLOOR_SKIP):
                continue
            if any(word in low for word in HARD):
                continue
            if name not in names:
                names.append(name)
    return names


_SHOP_REFUSE = None


def loot_key(name: str) -> str:
    """Carried corpse loot, without the count or pair words."""
    key = " ".join(name.lower().strip().rstrip(".").split())
    key = re.sub(
        r"^(?:a|an|some|the|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\s+",
        "",
        key,
    )
    key = re.sub(r"^(?:pairs of|pair of|suits of|suit of)\s+", "", key)
    return key


def refuse_forms(name: str) -> set[str]:
    """Singular and plural keys for one refused item name."""
    key = loot_key(name)
    forms = {key} if key else set()
    if not key:
        return forms
    if key.endswith("ies") and len(key) > 4:
        forms.add(key[:-3] + "y")
    elif key.endswith(("ses", "xes", "zes", "ches", "shes")):
        forms.add(key[:-2])
    elif key.endswith("s") and not key.endswith("ss"):
        forms.add(key[:-1])
    else:
        forms.add(key + "s")
    return forms


def _refuse_keys(items: list[str]) -> set[str]:
    keys: set[str] = set()
    for item in items:
        keys |= refuse_forms(item)
    return keys


def shop_refused(name: str) -> bool:
    """True when a general store has refused this item name."""
    global _SHOP_REFUSE
    if _SHOP_REFUSE is None:
        try:
            import disc_db
            _SHOP_REFUSE = _refuse_keys(disc_db.load_shop_refuse())
        except Exception:
            _SHOP_REFUSE = set()
    return bool(refuse_forms(name) & _SHOP_REFUSE)


SHOP_SAID_NO = (
    "not worth enough",
    "no value",
    "can not be sold",
    "cannot be sold",
)


def refused_in_reply(text: str) -> list[str]:
    """Item names a shop refused in one sell reply."""
    blob = plain(text)
    found = []
    for match in re.finditer(
        r"(?:the|a|an)\s+(.+?)\s+(?:is|are)\s+(?:not worth enough|of no value|not worth)",
        blob,
        re.I,
    ):
        found.append(loot_key(match.group(1)))
    for match in re.finditer(
        r"(?:the|a|an)\s+(.+?)\s+(?:can not|cannot) be sold",
        blob,
        re.I,
    ):
        found.append(loot_key(match.group(1)))
    return [name for name in found if name]


def remember_refuse(name: str, reply: str = "") -> None:
    """Save a general-store refusal so later loot drops that item."""
    global _SHOP_REFUSE
    names = [loot_key(name)] if name else []
    names.extend(refused_in_reply(reply))
    try:
        import disc_db
    except Exception:
        disc_db = None
    for item in names:
        if not item:
            continue
        if disc_db is not None:
            try:
                disc_db.add_shop_refuse(
                    item,
                    notes="Refused by a general store. Drop corpse loot of this name.",
                )
            except Exception:
                pass
        if _SHOP_REFUSE is None:
            _SHOP_REFUSE = set()
        _SHOP_REFUSE |= refuse_forms(item)


def is_junk(name: str) -> bool:
    """Unsaleable trash is dropped. Clothes, shoes, knives, and jewellery go in the backpack."""
    low = name.lower()
    if any(word in low for word in ("small knife", "soft leather shoes")):
        return True
    if any(word in low for word in SELL_KIND):
        return False
    if any(word in low for word in ("lantern", "yellow bottle", "torch", "cutlass", "sabre", "scabbard", "slip of paper", "gold ring", "pink bottle", "silver necklace")):
        return False
    if any(word in low for word in KEEP):
        return False
    trash = ("cudgel", "motley", "begging", "stick", "satchel", "post bag", "licence", "wellie", "ketchup", "helmet")
    return any(word in low for word in trash)


def item_cmd_name(name: str) -> str:
    """'worn' is a MUD keyword. Use 'cotton trousers', not 'worn cotton trousers'."""
    return re.sub(r"^worn\s+", "", name, flags=re.I)


def dropped_ok(text: str) -> bool:
    return "you drop" in text.lower()


def bury_dropped() -> None:
    """Clear dropped floor items. Send bury all only once."""
    send("bury all", timeout=20)


def pack(name: str) -> None:
    label = item_cmd_name(name)
    got = send(f"get {label}").lower()
    if "cannot find" in got or "no match" in got or "what?" in got:
        return
    if shop_refused(name) or is_junk(name):
        dropped_ok(send(f"drop {label}"))
        return
    if gold_ring_name(name):
        reply = send(f"put {label} in pouch").lower()
        if "closed" in reply:
            send("open pouch")
            send(f"put {label} in pouch")
        return
    send(f"put {label} in backpack")


def loot_blocked() -> bool:
    """Loot and sales wait until combat is over."""
    if still_fighting(console()):
        status("still fighting, not handling loot")
        return True
    return False


def fled_weapons_out() -> bool:
    tail = console()[-4000:].lower()
    return tail.rfind("your feet run away") > tail.rfind("you kill")


_club_away_depth = 0


def club_held() -> bool:
    text = plain(console()).lower()
    drawn = text.rfind("you draw a klatchian steel club")
    away = max(
        text.rfind("you sheathe the klatchian steel club"),
        text.rfind("you sheathe a klatchian steel club"),
        text.rfind("takes a klatchian steel club"),
    )
    return drawn > away


def sabre_held() -> bool:
    text = plain(console()).lower()
    drawn = max(
        text.rfind("you draw a cavalry sabre"),
        text.rfind("you draw the cavalry sabre"),
        text.rfind("you draw a sabre"),
        text.rfind("you draw the sabre"),
        # kill can bring the sabre out with no separate draw line.
        text.rfind("with your cavalry sabre"),
        text.rfind("with the cavalry sabre"),
        text.rfind("with your sabre"),
    )
    away = max(
        text.rfind("you sheathe the cavalry sabre"),
        text.rfind("you sheathe a cavalry sabre"),
        text.rfind("you sheathe the sabre"),
        text.rfind("you sheathe a sabre"),
        text.rfind("you sheathe one of the cavalry sabres"),
        text.rfind("takes a cavalry sabre"),
        text.rfind("takes a sabre"),
    )
    return drawn > away


def club_in_left() -> bool:
    text = plain(console()).lower()
    left = text.rfind("klatchian steel club from a belt loop into your left hand")
    other = max(
        text.rfind("klatchian steel club from a belt loop into your right hand"),
        text.rfind("you sheathe the klatchian steel club"),
        text.rfind("you sheathe a klatchian steel club"),
        text.rfind("takes a klatchian steel club"),
    )
    return left > other


def draw_club_left() -> None:
    """Draw the club into the left hand."""
    if club_missing():
        status("club missing")
        return
    if club_in_left():
        return
    send("draw club into left hand")
    status("club drawn into left hand")


def draw_for_combat() -> None:
    """If combat is already underway, draw any weapon that is still sheathed."""
    if not still_fighting(console()):
        return
    if not club_held() and not club_missing():
        draw_club_left()
        status("drew club for combat")
    if not sabre_held():
        # A failed draw means the sabre is already held or not sheathed.
        # Repeating it never draws the sabre and stalls the fight.
        text = plain(console()).lower()
        failed = text.rfind('don\'t have any sheathed weapons or shields matching "sabre"')
        sheathed = max(
            text.rfind("you sheathe the cavalry sabre"),
            text.rfind("you sheathe a cavalry sabre"),
            text.rfind("you sheathe the sabre"),
            text.rfind("you sheathe a sabre"),
            text.rfind("you sheathe one of the cavalry sabres"),
        )
        if failed > sheathed:
            return
        send("draw sabre")
        status("drew sabre for combat")


def club_missing() -> bool:
    """True after the club is taken and before it is drawn, gotten, or sheathed again."""
    text = plain(console()).lower()
    taken = max(
        text.rfind("takes a klatchian steel club from you"),
        text.rfind('don\'t have any sheathed weapons or shields matching "club"'),
    )
    back = max(
        text.rfind("you draw a klatchian steel club"),
        text.rfind("you draw the klatchian steel club"),
        text.rfind("you get a klatchian steel club"),
        text.rfind("you get the klatchian steel club"),
        text.rfind("you sheathe the klatchian steel club"),
        text.rfind("you sheathe a klatchian steel club"),
        text.rfind("the belt loop contains: a klatchian steel club"),
        text.rfind("the klatchian steel club is in the belt loop"),
    )
    return taken > back


def club_away() -> None:
    """Sheathe the sabre and club with sh before loot or a sale."""
    global _club_away_depth
    if loot_blocked():
        return
    if _club_away_depth == 0 and (club_held() or sabre_held()):
        send("sh", timeout=20)
        status("sh before loot")
    _club_away_depth += 1


def club_done() -> None:
    """Leave the club sheathed after loot or a sale."""
    global _club_away_depth
    if _club_away_depth > 0:
        _club_away_depth -= 1


def club_sheathe() -> None:
    """Sheathe the club after a kill, or after a fight that never started."""
    if still_fighting(console()) or fled_weapons_out():
        return
    if club_held():
        send("sheathe club")
        status("club sheathed")


def club_ready() -> None:
    """Draw the club to start a fight. Keep it sheathed while walking."""
    if _club_away_depth:
        return
    if still_fighting(console()) or fled_weapons_out():
        return
    if club_held() or club_missing():
        if club_missing():
            status("club missing")
        return
    draw_club_left()
    status("club ready")


def with_club_away(work):
    if loot_blocked():
        return None
    club_away()
    try:
        return work()
    finally:
        club_done()


def room_body(room: str) -> str:
    """Room description before the exit line, without map glyphs or weather."""
    text = plain(room)
    last = -1
    for token in [f">> {step!r}" for step in DIRS] + [">> 'look'"]:
        found = text.rfind(token)
        if found > last:
            last = found
    if last >= 0:
        newline = text.find("\n", last)
        text = text[newline + 1:] if newline >= 0 else text
    at = text.lower().rfind("obvious exit")
    body = text[:at] if at >= 0 else text
    body = re.sub(r"[|$\\/\-+*^@&%#~=<>0-9]", " ", body)
    lines = []
    for line in body.splitlines():
        low = " ".join(line.split()).lower()
        if not low:
            continue
        if low.startswith("the land is lit up"):
            continue
        if low.startswith("it is a ") and ("night" in low or "day" in low or "morning" in low):
            continue
        if "puffy clouds" in low or "no wind" in low:
            continue
        lines.append(" ".join(line.split()))
    return " ".join(lines)


def moonlit(room: str) -> bool:
    """The land lit by the moon means the room is outside."""
    text = plain(room).lower()
    return "land is lit" in text and "moon" in text


def outdoors(room: str) -> bool:
    """Open sky or outdoor weather means the room is outside."""
    text = plain(room).lower()
    return any(
        phrase in text
        for phrase in (
            "clear sky",
            "puffy clouds",
            "no wind",
            "land is lit",
            "summer's evening",
            "summer's day",
            "summer's morning",
            "summer's night",
            "winter's evening",
            "winter's day",
            "winter's morning",
            "winter's night",
            "spring's evening",
            "spring's day",
            "spring's morning",
            "spring's night",
            "autumn's evening",
            "autumn's day",
            "autumn's morning",
            "autumn's night",
        )
    )


# Keypad hunt planning considers in every room. The user walks only outside.
_fight_anywhere = False


@contextmanager
def fight_anywhere():
    """Allow consider and fight in every room for keypad hunt planning."""
    global _fight_anywhere
    previous = _fight_anywhere
    _fight_anywhere = True
    try:
        yield
    finally:
        _fight_anywhere = previous


def can_fight(room: str) -> bool:
    """Fight on streets, marketplaces, and other outdoor rooms. Not indoors."""
    if _fight_anywhere:
        return True
    if in_shop(room):
        return False
    return moonlit(room) or outdoors(room) or on_street(room) or on_marketplace(room)


def on_marketplace(room: str) -> bool:
    """True in an outdoor marketplace. Shops, stalls, and streets that only mention one stay out."""
    body = room_body(room).lower()
    if not body or "it's dark here" in body or "it is dark here" in body:
        return "marketplace" in plain(room).lower() and "it's dark here" not in plain(room).lower()
    sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", body) if part.strip()]
    first = sentences[0] if sentences else body
    place = next((part for part in sentences if part.startswith("this is ")), first)
    if "marketplace" not in place:
        return False
    indoor = (
        "shop", "store", "stall", "counter", "classroom", "institute",
        "house", "foyer", "pagoda", "pub", "tavern", "vault",
    )
    indoor_at = _first_word_at(place, indoor)
    market_at = place.find("marketplace")
    if indoor_at is not None and indoor_at < market_at:
        return False
    return True


def on_street(room: str) -> bool:
    """True only on a street or other named public way. Markets and interiors are not streets."""
    body = room_body(room).lower()
    if not body or "it's dark here" in body or "it is dark here" in body:
        return False
    sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", body) if part.strip()]
    first = sentences[0] if sentences else body
    if first.startswith("this is the entrance") or first.startswith("this is a room"):
        return False
    # Arrival lines such as "You move into the bustle and noise of the market"
    # come before the place sentence. Classify from the first "this is" sentence.
    place = next((part for part in sentences if part.startswith("this is ")), first)
    if place.startswith("this is the entrance") or place.startswith("this is a room"):
        return False
    street_at = _first_word_at(place, STREET_WORDS)
    off_at = _first_word_at(place, OFF_STREET)
    # "This is a quaint store on Filigree Street" is a shop. "This is Tuna Walk
    # beside the fish markets" is still the walk.
    if place.startswith("this is ") and off_at is not None and (street_at is None or off_at < street_at):
        return False
    if street_at is not None and "entrance to" not in place:
        return True
    return any(re.search(rf"\b{word}\b", body) for word in STREET_WORDS)


def _first_word_at(text: str, words: tuple[str, ...]) -> int | None:
    found = []
    for word in words:
        match = re.search(rf"\b{re.escape(word)}\b", text)
        if match:
            found.append(match.start())
    return min(found) if found else None


def in_shop(room: str) -> bool:
    """True inside a shop. A street that only mentions a shop is not inside."""
    text = plain(room).lower()
    at = text.rfind("obvious exit")
    body = text[:at] if at >= 0 else text
    if "counter" in body:
        return True
    if "outside" in body:
        return False
    shopish = any(
        word in body
        for word in (
            "quaint store",
            "general store",
            "general shop",
            "second-hand",
            "second hand",
            "shoppe",
        )
    )
    return shopish and len(exits_of(room)) == 1


def loot_floor(room: str) -> None:
    if loot_blocked():
        return
    if in_shop(room):
        status("skip street loot in shop")
        return
    if not floor_items(room):
        return

    def work() -> None:
        dropped = False
        for name in floor_items(room):
            before = len(console())
            pack(name)
            if "you drop" in console()[before:].lower():
                dropped = True
        if dropped:
            bury_dropped()

    with_club_away(work)


PRECIOUS_SKIP = ("note", "juggling", "pole", "sign", "poster")


def precious_floor(room: str) -> list[str]:
    """Silver and gold items listed on the ground after the exit line."""
    blob = " ".join(after_exits(room).split())
    found = []
    for match in re.finditer(r"(.+?) (?:is|are) on the (?:ground|floor)\b", blob, re.I):
        clause = match.group(1)
        here = re.search(r"\bhere and (.+)$", clause, re.I)
        if here:
            clause = here.group(1)
        clause = clause.replace(",", " and ")
        for part in re.split(r"\band\b", clause, flags=re.I):
            name = part.strip().rstrip(".")
            name = re.sub(r"^(?:a|an|some|the)\s+", "", name, flags=re.I)
            name = re.sub(
                r"^(?:one|two|three|four|five|six|seven|eight|nine|ten|\d+)\s+",
                "",
                name,
                flags=re.I,
            )
            name = re.sub(r"^(?:pairs of|pair of)\s+", "", name, flags=re.I)
            low = name.lower()
            if not re.search(r"\b(?:silver|gold)\b", low):
                continue
            if any(word in low for word in PRECIOUS_SKIP):
                continue
            if name and name.lower() not in [item.lower() for item in found]:
                found.append(name)
    return found


def gold_ring_name(name: str) -> bool:
    """A gold ring, not a gold-bound chest or the worn yellow stone ring."""
    low = name.lower()
    return "gold" in low and "ring" in low and "gold-bound" not in low and "gold bound" not in low


def wear_gold_rings() -> None:
    """Wear carried gold rings. Pack any the fingers will not take."""
    for _ in range(12):
        send("inv", timeout=20)
        time.sleep(0.3)
        text = console()
        at = text.rfind(">> 'inv'")
        fresh = text[at:] if at >= 0 else ""
        rings = [name for name in carried_items(fresh) if gold_ring_name(name)]
        if not rings:
            return
        label = item_cmd_name(rings[0])
        reply = send(f"wear {label}", timeout=20).lower()
        if any(bad in reply for bad in ("cannot", "can't", "what?", "no match", "not wearing")):
            send(f"put {label} in backpack")
            return
        if "you " not in reply:
            send(f"put {label} in backpack")
            return


def stow_gold_rings() -> None:
    """Put carried gold rings in the worn shoulder pouch."""
    for _ in range(12):
        send("inv", timeout=20)
        time.sleep(0.3)
        text = console()
        at = text.rfind(">> 'inv'")
        fresh = text[at:] if at >= 0 else ""
        rings = [name for name in carried_items(fresh) if gold_ring_name(name)]
        if not rings:
            return
        label = item_cmd_name(rings[0])
        reply = send(f"put {label} in pouch", timeout=20).lower()
        if "closed" in reply:
            send("open pouch", timeout=20)
            reply = send(f"put {label} in pouch", timeout=20).lower()
        if "you put" not in reply:
            status(f"pouch missed {label}")
            return


def loot_precious(room: str) -> None:
    """Pick up ground silver and gold. Gold rings go in the pouch."""
    if loot_blocked():
        return
    if in_shop(room):
        status("skip street loot in shop")
        return
    names = precious_floor(room)
    if not names:
        return

    def work() -> None:
        dropped = False
        for name in names:
            label = item_cmd_name(name)
            before = len(console())
            got = send(f"get {label}", timeout=20).lower()
            if "cannot find" in got or "no match" in got or "what?" in got:
                continue
            if gold_ring_name(label):
                stow_gold_rings()
            else:
                send(f"put {label} in backpack")
            if "you drop" in console()[before:].lower():
                dropped = True
            status(f"loot {label}")
        if dropped:
            bury_dropped()

    with_club_away(work)


def carried_items(text: str) -> list[str]:
    """Names on the inventory Carrying line. Held and worn gear are not listed there."""
    blob = plain(text)
    low = blob.lower()
    at = low.rfind("carrying:")
    if at < 0:
        return []
    blob = blob[at:].split(":", 1)[1]
    stop = len(blob)
    for marker in ("your purse", "\n>", "\n>>"):
        hit = blob.lower().find(marker)
        if hit >= 0:
            stop = min(stop, hit)
    blob = " ".join(blob[:stop].split())
    if not blob or blob.lower().startswith("nothing"):
        return []
    blob = blob.replace(" and ", ", ")
    names = []
    for part in blob.split(","):
        name = part.strip().rstrip(".")
        name = re.sub(
            r"^(?:a|an|some|the|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\s+",
            "",
            name,
            flags=re.I,
        )
        name = re.sub(r"^(?:pairs of|pair of|suits of|suit of)\s+", "", name, flags=re.I)
        if name and name.lower() not in [item.lower() for item in names]:
            names.append(name)
    return names


def pack_carried() -> None:
    """Pack only the Carrying line of the inv just taken. Holding and Wearing stay put."""
    if loot_blocked():
        return
    if _club_away_depth == 0:
        with_club_away(_pack_carried_now)
        return
    _pack_carried_now()


def _pack_carried_now() -> None:
    send("inv", timeout=20)
    time.sleep(0.4)
    text = console()
    at = text.rfind(">> 'inv'")
    fresh = text[at:] if at >= 0 else ""
    dropped = False
    for name in carried_items(fresh):
        if "lantern" in name.lower():
            continue
        # General-store refusals stay on the ground. They are not packed.
        label = item_cmd_name(name)
        if shop_refused(name) or is_junk(name):
            if dropped_ok(send(f"drop {label}")):
                dropped = True
            continue
        if gold_ring_name(name):
            stow_gold_rings()
            continue
        send(f"put {label} in backpack")
    if dropped:
        bury_dropped()


def iai_started(chunk: str) -> bool:
    """True when iai actually opened combat or already killed the target."""
    low = chunk.lower()
    if "can't muster the energy" in low or "cannot muster the energy" in low:
        return False
    if "you kill" in low:
        return True
    if (
        "you draw the sabre" in low
        or "you draw the cavalry sabre" in low
        or "sweeping slash" in low
    ):
        return True
    return still_fighting(chunk)


def start_fight(idword: str) -> str:
    """Draw the club into the left hand, warcry, then iai with the sheathed sabre."""
    if idword.lower().strip(".") in NEVER_TARGET:
        status(f"skip {idword}")
        return ""
    # A consider reply has no exits. Read the room again before deciding it is indoors.
    room = latest_room(console())
    if "obvious exit" not in plain(room).lower():
        send("look")
        room = latest_room(console())
    if not can_fight(room):
        status("skip indoors")
        return ""
    if watchman_present():
        status("skip watchman present")
        return ""
    if ignored_pest(idword):
        status(f"skip {idword}")
        return ""
    room = latest_room(console())
    if any(named_character(name, room) and idword in name.lower() for name in beings(room)):
        status(f"skip {idword}")
        return ""
    if in_shop(room) and not any(
        iai_prey(name) and idword in name.lower() for name in beings(room)
    ):
        status("skip shopkeeper")
        return ""
    chunk = ""
    for _ in range(10):
        # iai draws the sabre itself. A sabre already in hand must be sheathed first.
        if sabre_held():
            send("sheathe sabre")
            status("sabre sheathed for iai")
        # clubiai runs the draw, warcry, and iai as one alias.
        chunk = send(f"clubiai {idword}")
        status("warcry")
        low = chunk.lower()
        if (
            "syntax" in low
            or "what?" in low
            or "cannot find any living" in low
            or "sheathed weapons" in low
        ):
            status("iai failed")
            club_sheathe()
            return chunk
        # iai needs the sabre sheathed. A drawn sabre replies Cannot find "sabre".
        if 'cannot find "sabre"' in low or "cannot find 'sabre'" in low:
            send("sheathe sabre")
            status("sabre sheathed for iai")
            continue
        if iai_started(chunk):
            return chunk
        if "you cannot attack" in low:
            status(f"skip {idword}")
            club_sheathe()
            return chunk
        # Out of guild points: iai can print without starting the fight.
        status("iai no combat, wait 30")
        time.sleep(30)
        send("look")
        room = latest_room(console())
        names = " ".join(beings(room)).lower()
        if idword not in names:
            status(f"left {idword}")
            club_sheathe()
            return chunk
    status("iai no combat")
    club_sheathe()
    return chunk


def sheathe_sabres() -> None:
    tail = console()[-4000:].lower()
    if still_fighting(tail):
        status("still fighting, not sheathing")
        return
    # A wimpy flee leaves both weapons out. Sheathing is what let the thief catch up.
    if fled_weapons_out():
        status("fled, weapons stay out")
        return
    send("sh", timeout=20)
    status("sh")


def sheathe_cutlasses() -> None:
    """Old name kept for hunt scripts. Sheathes the sabre and the club."""
    sheathe_sabres()


def loot_corpse() -> None:
    if loot_blocked():
        return

    def work() -> None:
        send("loot", timeout=60)

    with_club_away(work)


def sheathe_and_loot() -> None:
    """Sheathe and loot in one tick."""
    if loot_blocked():
        return
    if fled_weapons_out():
        status("fled, weapons stay out")
        return
    send("shloot", timeout=10)
    status("shloot")


def fresh_fight_room() -> str:
    # A kill leaves the previous room text in the console. Look once for the live room.
    send("look")
    return latest_room(console())


def finish_fight(idword: str, chunk: str):
    # start_fight returns "" on a skip. That is not a kill, so do not sheathe or loot.
    if not chunk:
        return None
    low = chunk.lower()
    if (
        "iai failed" in low
        or "syntax" in low
        or "cannot find any living" in low
        or "can't muster the energy" in low
        or "cannot muster the energy" in low
        or (not iai_started(chunk) and "you kill" not in low)
    ):
        return None
    if "you kill" not in chunk.lower():
        chunk = wait_kill(idword, chunk)
    if chunk == "BAIL":
        return "bail"
    if "your feet run away" in chunk.lower():
        return "fled"
    sheathe_and_loot()
    return "killed"


def fight_room(room: str) -> None:
    # Each turn, take silver and gold off the ground before fighting.
    loot_precious(room)
    if still_fighting(console()):
        draw_for_combat()
    if not can_fight(room):
        status("skip indoors")
        return
    # Pests are ignored. Consider only when one other NPC remains.
    if watchman_present(room):
        status("skip watchman present")
        return
    if in_shop(room):
        status("skip shopkeeper")
        return
    ids = fight_candidates(room)
    if not ids:
        return
    full = ids[0]
    if ignored_pest(full) or "troll" in full.lower():
        status(f"skip {full.split()[-1].lower()}")
        return
    if named_character(full, room):
        status(f"skip {full.split()[-1].lower()}")
        return
    idword = full.split()[-1].lower().strip(".")
    # Scenery can parse as a lone "it", "lamp", or "signpost". Those are never targets.
    if not idword or idword in NEVER_TARGET or full.lower().strip() in NEVER_TARGET:
        status(f"skip {idword or full}")
        return
    if re.search(r"\blamp\b", full.lower()):
        status("skip lamp")
        return
    if re.search(r"\bsignposts?\b", full.lower()):
        status("skip signpost")
        return
    # Shopkeepers are often named "shop owner". Never consider or fight them.
    if any(word in full.lower() for word in HARD):
        status(f"skip {idword}")
        return
    if in_shop(room):
        status("skip shopkeeper")
        return
    looked = send(f"consider {idword}")
    # Priest and priestess match "priest". Never kill them.
    if any(word in full.lower() for word in HARD) or not consider_ok(looked):
        status(f"skip {idword}")
        return
    return finish_fight(idword, start_fight(idword))


BACK = {
    "north": "south",
    "south": "north",
    "east": "west",
    "west": "east",
    "northeast": "southwest",
    "southwest": "northeast",
    "northwest": "southeast",
    "southeast": "northwest",
    "up": "down",
    "down": "up",
}


def move_away(rooms: int = 5) -> None:
    """Leave a fight that must not be finished. Flee is not a command."""
    back = ""
    for _ in range(rooms):
        room = latest_room(console())
        found = exits_of(room)
        choices = [step for step in found if step != back] or found
        if not choices:
            halt(f"no exit to move away exits={found}")
        step = choices[0]
        chunk = send(step)
        if "can't go" in chunk.lower() or "cannot go" in chunk.lower() or "locked" in chunk.lower():
            others = [item for item in choices if item != step]
            if not others:
                halt(f"blocked {step}")
            step = others[0]
            send(step)
        status(f"away {step}")
        back = BACK.get(step, "")


def one_exit_leave(room: str) -> bool:
    found = exits_of(room)
    if len(found) != 1:
        return False
    status(f"leave {found[0]}")
    send(found[0])
    return True


def act_here() -> str:
    text = console()
    if not still_fighting(since_move(text)):
        send("look")
        text = console()
    room = latest_room(text)
    if still_fighting(since_move(text)):
        draw_for_combat()
        room = latest_room(text)
        ids = living_ids(room)
        if any(any(word in name.lower() for word in HARD) for name in ids):
            move_away(5)
            status("moved away")
            return "ok"
        if ids:
            ended = wait_kill(ids[0], since_move(text))
            if ended == "BAIL":
                move_away(3)
                status("left under 30")
                return "ok"
            if isinstance(ended, str) and "your feet run away" in ended.lower():
                return "ok"
            sheathe_and_loot()
        else:
            room_now = after_exits(latest_room(console())).lower()
            if "fighting" in room_now:
                while still_fighting(since_move(console())):
                    time.sleep(0.4)
        text = console()
    room = latest_room(text)
    if one_exit_leave(room):
        return "left"
    loot_floor(room)
    fight_room(latest_room(console()))
    return "ok"


def fresh_text(text: str) -> str:
    """Room text after the latest command echo."""
    at = last_echo_at(text)
    if at < 0:
        return text[-1800:]
    nl = text.find("\n", at)
    return text[nl + 1:] if nl >= 0 else text[-1800:]


def walk_to(goal: str) -> None:
    """Walk the saved shortest route to a location. Does not fight."""
    import route_graph

    send("look")
    here = ""
    for _ in range(4):
        here = route_graph.identify(plain(fresh_text(console())))
        if here:
            break
        time.sleep(0.8)
    dest = route_graph.resolve(goal)
    if not here:
        halt("this room is not saved")
    if not dest:
        halt(f"no single saved room matches {goal}")
    steps = route_graph.shortest(here, dest)
    if steps is None:
        halt(f"no linked route from {here} to {dest}")
    status(f"route {len(steps)} steps: {here} -> {dest}")
    for direction, expected in steps:
        found = exits_of(fresh_text(console()))
        if direction not in found:
            halt(f"missing {direction} exits={found}")
        chunk = send(direction)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            halt(f"blocked {direction}")
        arrived = route_graph.identify(plain(fresh_text(console())))
        status(f"{direction} -> {arrived or expected}")
    status(f"arrived {dest}")


def walk(steps: list[str]) -> None:
    for step in steps:
        if act_here() == "left":
            halt("one exit off the route")
        room = latest_room(console())
        found = exits_of(room)
        here = plain(room).lower()
        exit_at = here.rfind("obvious exit")
        here = here[max(0, exit_at - 500):exit_at]
        if step == "northwest" and "northwestern extreme of upper broadway" in here:
            halt("priest holds the gate")
        if step not in found:
            halt(f"missing {step} exits={found}")
        chunk = send(step)
        if "can't go" in chunk.lower() or "cannot go" in chunk.lower():
            halt(f"blocked {step}")
    act_here()


def backpack_items(text: str) -> list[str]:
    """Names from the backpack's one-line 'full with' list."""
    blob = plain(text)
    low = blob.lower()
    at = low.rfind("full with:")
    if at < 0:
        at = low.rfind("contains:")
    if at < 0:
        return []
    blob = blob[at:]
    cut = blob.find(">")
    if cut >= 0:
        blob = blob[:cut]
    colon = blob.find(":")
    blob = blob[colon + 1:]
    blob = re.split(r"(?i)\bit is\b", blob, maxsplit=1)[0]
    blob = " ".join(blob.split())
    blob = blob.replace(" and ", ", ")
    names = []
    for part in blob.split(","):
        name = part.strip().rstrip(".")
        name = re.sub(
            r"^(?:a|an|some|the|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\s+",
            "",
            name,
            flags=re.I,
        )
        name = re.sub(r"^(?:pairs of|pair of)\s+", "", name, flags=re.I)
        if name and name.lower() not in [item.lower() for item in names]:
            names.append(name)
    return names


def sellable(name: str) -> bool:
    low = name.lower()
    if any(word in low for word in KEEP):
        return False
    return any(word in low for word in SELL_KIND)


def trashloot_text() -> str:
    """Live trashloot expansion, including any except clause."""
    chunk = " ".join(plain(send("nickname trashloot", timeout=20)).split())
    marker = "nickname trashloot expands to "
    at = chunk.lower().find(marker)
    if at < 0:
        return ""
    text = chunk[at + len(marker) :].strip()
    if text.endswith("."):
        text = text[:-1].strip()
    return text


def refused_names(text: str) -> list[str]:
    """Item names a general store refused in this reply."""
    found = []
    suffixes = (
        " is not worth enough to accept.",
        " are not worth enough to accept.",
        " has no value here.",
        " have no value here.",
        " can not be sold here.",
        " cannot be sold here.",
    )
    for line in plain(text).splitlines():
        low = " ".join(line.lower().split())
        name = ""
        for suffix in suffixes:
            if low.endswith(suffix):
                name = low[: -len(suffix)].strip()
                break
        if not name:
            continue
        for prefix in ("the ", "a ", "an "):
            if name.startswith(prefix):
                name = name[len(prefix) :]
                break
        for prefix in ("pair of ", "pairs of "):
            if name.startswith(prefix):
                name = name[len(prefix) :]
                break
        if name and name not in found:
            found.append(name)
    for line in plain(text).splitlines():
        low = " ".join(line.lower().split())
        if not low.startswith("you cannot sell "):
            continue
        name = low[len("you cannot sell ") :].strip().rstrip(".")
        name = re.sub(
            r"^(?:a|an|the|some|one|two|three|four|five|six|seven|eight|nine|ten|\d+)\s+",
            "",
            name,
        )
        name = re.sub(r"^(?:pairs? of)\s+", "", name)
        if name and name not in found:
            found.append(name)
    return found


def remember_store_refuse(text: str) -> None:
    """If a store refused an item, add it to trashloot when it is missing."""
    refused = refused_names(text)
    if not refused:
        return
    sold = " ".join(plain(text).lower().split())
    current = trashloot_text()
    if not current:
        current = trashloot_text()
    if not current:
        status("trashloot unread")
        return
    body, except_bit = (current.split(" except ", 1) + [""])[:2]
    names = [part.strip() for part in body.split("&") if part.strip()]
    added = []
    for name in refused:
        if name in names:
            continue
        # A mixed stack can refuse one pair and still buy the rest.
        if re.search(rf"you sell [^.]*\b{re.escape(name)}\b", sold):
            status(f"sold and refused {name}")
            continue
        names.append(name)
        added.append(name)
    if not added:
        return
    tail = f" except {except_bit}" if except_bit else ""
    send(f"nickname {'&'.join(names)}{tail} as trashloot", timeout=20)
    checked = trashloot_text().lower()
    missing = [name for name in added if name not in checked]
    if missing:
        status("trashloot missed " + ", ".join(missing))
        return
    status("trashloot added " + ", ".join(added))


SELL_KEEP = (
    "dictionary", "receipt", "rain cloak", "cloak", "oil", "gold ring",
    "waterskin", "pouch", "backpack", "scabbard", "sabre", "club",
    "cutlass", "collector", "torch", "lantern", "paper", "tea",
)
COIN_WORDS = (
    "dollar", "pence", "penny", "coin", "money", "royal", "rhinu", "talent",
    "obol", "derech", "ducat", "forin", "livre", "guilder", "farthing",
    "sovereign", "shilling", "florin",
)


def is_coin(name: str) -> bool:
    """True for purse money. A sale must never offer coins."""
    low = name.lower().strip()
    for word in COIN_WORDS:
        if word == "royal":
            # "Ankh-Morpork royal" is money. "royal blue" is a colour on loot.
            if re.search(r"(?<![a-z])royals?$", low) or re.search(r"(?<![a-z])royals?\s+coins?(?![a-z])", low):
                return True
            continue
        if re.search(rf"(?<![a-z]){re.escape(word)}s?(?![a-z])", low):
            return True
    return False


SHRAPNEL_WORDS = (
    "pence", "ten-pence", "half-dollar", "half-penny", "half-pennies",
    "obol", "toon", "saveloy",
)


def is_shrapnel(name: str) -> bool:
    """Small coins kept in the backpack for the guild trainer."""
    low = name.lower()
    return any(word in low for word in SHRAPNEL_WORDS)


def sell_keep(name: str) -> bool:
    """Coins stay out of a general-store sale. Other carried and backpack items are sold."""
    return is_coin(name)


def backpack_stacks(text: str) -> list[tuple[int, bool, str]]:
    """Return (count, is_pair, name) from the latest backpack listing."""
    blob = plain(text)
    low = blob.lower()
    at = low.rfind("full with:")
    if at < 0:
        at = low.rfind("contains:")
    if at < 0:
        return []
    blob = blob[at:]
    cut = blob.find(">")
    if cut >= 0:
        blob = blob[:cut]
    colon = blob.find(":")
    blob = blob[colon + 1 :] if colon >= 0 else blob
    blob = re.split(r"(?i)\bit is\b", blob, maxsplit=1)[0]
    blob = " ".join(blob.split()).replace(" and ", ", ")
    counts = {
        "a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
        "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
        "twelve": 12,
    }
    stacks = []
    for part in blob.split(","):
        raw = part.strip().rstrip(".")
        if not raw:
            continue
        count = 1
        first, _, rest = raw.partition(" ")
        if first.isdigit():
            count = int(first)
            raw = rest
        elif first.lower() in counts:
            count = counts[first.lower()]
            raw = rest
        pairs = bool(re.match(r"(?i)pairs? of\s+", raw))
        name = re.sub(r"(?i)^pairs? of\s+", "", raw).strip()
        name = re.sub(r"(?i)^worn\s+", "", name)
        name = name.replace('"', "")
        if name:
            stacks.append((count, pairs, name))
    return stacks


def stack_words(count: int, pairs: bool, name: str) -> str:
    if pairs and count > 1:
        return f"{count} pairs of {name}"
    if count > 1:
        return f"{count} {name}"
    if pairs:
        return f"pair of {name}"
    return name


def shop_full(text: str) -> bool:
    low = text.lower()
    return any(phrase in low for phrase in FULL) or "isn't buying" in low or "is not buying" in low


def sell_one_stack(count: int, pairs: bool, name: str) -> str:
    """Sell one gotten stack. A full shop waits 10 seconds and retries."""
    if is_coin(name):
        status(f"not selling coins {name}")
        return ""
    label = stack_words(count, pairs, name)
    waits = 0
    while True:
        sold = send(f"sell {label}", timeout=30)
        low = sold.lower()
        if shop_full(low):
            send(f"put {label} in backpack", timeout=20)
            waits += 1
            status(f"shop full, wait 10 {label}")
            if waits > 8:
                return sold
            time.sleep(10)
            got = send(f"get {label} from backpack", timeout=20)
            if "cannot find" in got.lower() or "no match" in got.lower():
                return got
            continue
        if "can't cope" in low or "cannot cope" in low:
            # The shop bought only part of the stack. Sell the rest one piece at a time.
            replies = [sold]
            piece = stack_words(1, pairs, name)
            for _ in range(max(count, 1)):
                one = send(f"sell {piece}", timeout=30)
                if shop_full(one.lower()):
                    send(f"put {piece} in backpack", timeout=20)
                    time.sleep(10)
                    send(f"get {piece} from backpack", timeout=20)
                    one = send(f"sell {piece}", timeout=30)
                replies.append(one)
                if "you sell" not in one.lower():
                    return "\n".join(replies)
            return "\n".join(replies)
        return sold


def sell_carried_loot() -> bool:
    """Sell unkept carried loot one item at a time. True if a refusal was dropped."""
    dropped = False
    skipped = set()
    for _ in range(30):
        listing = send("inv", timeout=25)
        names = [
            name
            for name in carried_items(listing)
            if not sell_keep(name) and name.lower() not in skipped
        ]
        if not names:
            break
        name = names[0]
        label = item_cmd_name(name)
        if is_coin(name) or is_coin(label):
            skipped.add(name.lower())
            status(f"not selling coins {label}")
            continue
        waits = 0
        sold = ""
        while True:
            sold = send(f"sell {label}", timeout=30)
            low = sold.lower()
            if shop_full(low):
                waits += 1
                status(f"shop full, wait 10 {label}")
                if waits > 8:
                    break
                time.sleep(10)
                continue
            break
        remember_store_refuse(sold)
        low = sold.lower()
        if "you sell" in low:
            status(f"sold carried {label}")
            continue
        if shop_full(low):
            skipped.add(name.lower())
            status(f"still full {label}")
            continue
        if "previously decided to keep" in low:
            skipped.add(name.lower())
            status(f"kept {label}")
            continue
        if any(phrase in low for phrase in REFUSAL) or "you cannot sell" in low:
            send(f"drop {label}", timeout=20)
            dropped = True
            skipped.add(name.lower())
            status(f"refused {name}")
            continue
        skipped.add(name.lower())
        status(f"unsold carried {label}")
    return dropped


def stow_shrapnel() -> None:
    """Put shrapnel in the backpack. Dollars and ten-dollars stay in the purse."""
    send("pib shrapnel", timeout=20)
    listing = plain(send("inv", timeout=25))
    purse = ""
    for line in listing.splitlines():
        if line.lower().startswith("your purse contains"):
            purse = line
    for count, name in re.findall(
        r"(\d+|one|some)\s+(Ankh-Morpork (?:pence|ten-pence|half-dollars?))",
        purse,
        re.I,
    ):
        if count.lower() in ("one", "some"):
            send(f"put {name} in backpack", timeout=20)
        else:
            send(f"put {count} {name} in backpack", timeout=20)


def empty_sale_load() -> None:
    """Leave shrapnel in the backpack. Sale cleanup does not stow leftovers elsewhere."""
    stow_shrapnel()
    packed = send("look in backpack", timeout=25)
    carried = carried_items(send("inv", timeout=25))
    left = [
        stack
        for stack in backpack_stacks(packed)
        if not is_shrapnel(stack[2])
    ]
    if left or carried:
        status(
            "sale load left bp="
            + ",".join(stack_words(*stack) for stack in left)
            + " carried="
            + ",".join(carried)
        )
        return
    status("shrapnel left in backpack")


def sell_satchel_silver() -> bool:
    """After carried and backpack sales, sell unkept silver items from the satchel one at a time."""
    dropped = False
    skipped = set()
    for _ in range(40):
        listing = send("look satchel", timeout=25)
        stacks = []
        for count, pairs, name in backpack_stacks(listing):
            low_name = name.lower()
            if "silver" not in low_name or low_name in skipped:
                continue
            if "needle" in low_name or is_coin(name):
                continue
            stacks.append((count, pairs, name))
        if not stacks:
            break
        _count, pairs, name = stacks[0]
        one = name
        if _count > 1 and one.lower().endswith("s") and not one.lower().endswith("ss"):
            one = one[:-1]
        label = stack_words(1, pairs, one)
        got = send(f"get {label} from satchel", timeout=20)
        got_low = got.lower()
        if "cannot find" in got_low or "no match" in got_low or "you get" not in got_low:
            skipped.add(name.lower())
            status(f"satchel silver skip {label}")
            continue
        if "fumbled" in got_low:
            send(f"get {label}", timeout=20)

        waits = 0
        while True:
            sold = send(f"sell {label}", timeout=30)
            low = sold.lower()
            if shop_full(low):
                waits += 1
                status(f"shop full, wait 10 {label}")
                if waits > 8:
                    break
                time.sleep(10)
                continue
            if "can't cope" in low or "cannot cope" in low:
                again = send(f"sell {label}", timeout=30)
                sold = sold + "\n" + again
                low = sold.lower()
            break

        remember_store_refuse(sold)
        if "you sell" in low:
            status(f"sold satchel silver {label}")
            continue
        if shop_full(low):
            skipped.add(name.lower())
            status(f"still full {label}")
            continue
        if "previously decided to keep" in low:
            skipped.add(name.lower())
            status(f"kept {label}")
            continue
        if any(phrase in low for phrase in REFUSAL) or "you cannot sell" in low:
            send(f"drop {label}", timeout=20)
            dropped = True
            skipped.add(name.lower())
            status(f"refused {name}")
            continue
        skipped.add(name.lower())
        status(f"unsold satchel silver {label}")
    return dropped


def sell_stacks() -> None:
    """Sell carried loot, then backpack loot, then silver from the satchel, and leave shrapnel in the backpack."""
    if loot_blocked():
        return

    def work() -> None:
        skipped = set()
        dropped = sell_carried_loot()
        for _ in range(40):
            listing = send("look in backpack", timeout=25)
            stacks = [
                stack
                for stack in backpack_stacks(listing)
                if not sell_keep(stack[2]) and stack[2].lower() not in skipped
            ]
            if not stacks:
                break
            count, pairs, name = stacks[0]
            label = stack_words(count, pairs, name)
            if is_coin(name) or is_coin(label):
                skipped.add(name.lower())
                status(f"not selling coins {label}")
                continue
            got = send(f"get {label} from backpack", timeout=20)
            if ("cannot find" in got.lower() or "no match" in got.lower()) and label != name:
                got = send(f"get {name} from backpack", timeout=20)
            if "cannot find" in got.lower() or "no match" in got.lower():
                skipped.add(name.lower())
                status(f"sell skip {label}")
                continue
            sold = sell_one_stack(count, pairs, name)
            remember_store_refuse(sold)
            low = sold.lower()
            if "you sell" in low:
                status(f"sold {label}")
                continue
            if shop_full(low):
                skipped.add(name.lower())
                status(f"still full {label}")
                continue
            if any(phrase in low for phrase in REFUSAL) or "you cannot sell" in low:
                send(f"drop {label}", timeout=20)
                dropped = True
                skipped.add(name.lower())
                status(f"refused {name}")
                continue
            send(f"put {label} in backpack", timeout=20)
            skipped.add(name.lower())
            status(f"unsold {label}")
        if sell_carried_loot():
            dropped = True
        if sell_satchel_silver():
            dropped = True
        if sell_carried_loot():
            dropped = True
        if dropped:
            bury_dropped()
        stow_shrapnel()
        empty_sale_load()




    with_club_away(work)


def sell_pack() -> None:
    if loot_blocked():
        return

    def work() -> None:
        chunk = send("south")
        if "can't go" in chunk.lower():
            halt("no south shop")
        sell_stacks()
        send("north")

    with_club_away(work)


def train() -> int:
    for skill in SKILLS:
        while True:
            chunk = send(f"advance {skill}", timeout=20)
            low = chunk.lower()
            if "you advance" in low or "advanced" in low:
                continue
            status(f"next {skill}")
            break
    scored = send("score", timeout=25)
    match = re.search(r"your current experience is\s+(\d+)", scored.lower())
    if not match:
        halt("no experience line")
    total = int(match.group(1))
    status(f"xp {total}")
    return total


def wait_room() -> None:
    deadline = time.time() + 90
    while time.time() < deadline:
        if "obvious exit" in console().lower():
            return
        time.sleep(1)
    halt("no room after login")


def at_drum(room: str) -> bool:
    """The Drum door is north, south, east, and west. God Street is a five-exit junction."""
    found = set(exits_of(room))
    low = plain(room).lower()
    return found == {"north", "south", "east", "west"} and ("drum" in low or "filigree" in low)


def leave_short_street() -> None:
    """North along Short Street to the Drum, then east to Shelox. Do not turn onto God Street."""
    for _ in range(12):
        act_here()
        room = latest_room(console())
        if at_drum(room):
            break
        found = exits_of(room)
        if "north" not in found:
            halt(f"missing north exits={found}")
        send("north")
    if not at_drum(latest_room(console())):
        halt("not at the drum")
    walk(["east", "east", "east"])


def at_shop_street() -> bool:
    low = here_text()
    return "shelox" in low or "cured head" in low


def here_text() -> str:
    """Only the latest room, so an older Broadway line cannot pick the route."""
    text = plain(console())
    at = text.lower().rfind("obvious exit")
    if at < 0:
        return text[-800:].lower()
    return text[max(0, at - 1400):at + 160].lower()


def main() -> None:
    wait_room()
    if still_fighting(console()[-5000:]):
        act_here()
    room = here_text()
    if "vomit" in room and "short street" in room:
        # South of the Drum door. The pub is north of the next room; do not enter it.
        walk(["north", "east", "east", "east"])
    elif "assassins' guild" in room or "assassins guild" in room or "guilds carriage" in room:
        walk(["southwest", "west", "west"])
    elif "lower broadway enters peasant parade" in room:
        # Southwest is the northwest corner. Northwest is the Brass Bridge.
        walk(["southwest", "west", "southwest", "west", "west"])
    elif "northwest corner of peasant parade" in room:
        # West is Filigree. Do not take the trainer path; that ends at the priest's gate.
        walk(["west", "southwest", "west", "west"])
    elif "southeast part of widdershins broadway" in room:
        # Fled here on the way back. Next planned steps are east, then the gate.
        walk(TO_TRAINER[22:])
    elif "southeast end of widdershins broadway" in room:
        walk(TO_TRAINER[23:])
    elif "widdershins broadway bends" in room:
        walk(TO_SHOP[6:])
    elif "high wall blocks the view" in room and "northwest" not in room:
        walk(TO_SHOP[5:])
    elif "northwestern extreme of upper broadway" in room:
        # Northwest is the gate. The priest is there. Shop loop leaves by southwest.
        walk(TO_SHOP[2:])
    elif "big pillory" in room:
        # North from the pillory is the bodyguard. The shop route goes northeast.
        walk(TO_SHOP[13:])
    elif "joculators" in room:
        # Fools' Guild door is west. The shop route continues north.
        walk(TO_SHOP[10:])
    elif "long bench" in room and "filigree" in room:
        # One east of the Shelox corner. West returns to the shop street.
        walk(["west"])
    elif "hatchett" in room:
        walk(TO_SHOP)
    elif "god street and baker street" in room:
        # East of Short Street. West returns to the Drum road. Do not go south.
        walk(["west", "west"])
        leave_short_street()
    elif "god street" in room:
        # Short Street is west. This street has no north exit.
        walk(["west"])
        leave_short_street()
    elif "short street" in room:
        # Mid Short Street. The priestess is south. North returns to the Drum.
        leave_short_street()
    elif at_shop_street():
        pass
    elif "kicklebury" in room:
        walk(FROM_KICKLEBURY)
        return
    else:
        halt("off the planned route")
    while True:
        # Broadway first, and stop before the priest gate. Then the Drum
        # and Short Street, then sell. Refused goods are dropped.
        walk(TO_TRAINER[:24])
        walk(TO_SHOP[2:])
        walk(DRUM_LOOP)
        sell_pack()


if __name__ == "__main__":
    main()
