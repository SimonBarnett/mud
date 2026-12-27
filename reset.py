"""Reset after a planned hunt that ends at the Trainer.

Area hunts do not use this routine.
Order: get money from the backpack, train until experience runs out, repair only damaged kept items, vault coins other than Morporkian coin and gold things, hone the sabre, refill the waterskin, drop empty bottles, then deposit all Ankh-Morpork coin.
A later hunt count or keep-going request starts the planned hunt again.
The Reset tab tickboxes in reset-steps.json choose which of those tasks run.
"""
import json
import re
import sys
import time
from pathlib import Path

import damage_repair
import hatchett_train
import hunt_loop as h

RESET_STEPS_PATH = Path(__file__).resolve().parent / "reset-steps.json"
RESET_STEP_DEFAULTS = {
    "coins_dobin": True,
    "train": True,
    "mount": True,
    "repair": True,
    "repair_weapons": True,
    "repair_armor": True,
    "repair_leather": True,
    "repair_cloth": True,
    "vault": True,
    "gold": True,
    "waterskin": True,
    "hone": True,
    "local_morporkian": True,
    "local_agatean": False,
    "local_lancre": False,
    "local_ephebe": False,
    "local_djelibeybi": False,
    "local_sto_lat": False,
    "vault_except_local": True,
    "bottles": True,
    "deposit_local": True,
    "stats": True,
}
LOCAL_COINS = (
    ("local_morporkian", "casham"),
    ("local_agatean", "cashbp"),
    ("local_lancre", "cashla"),
    ("local_ephebe", "cashep"),
    ("local_djelibeybi", "cashdj"),
    ("local_sto_lat", "cashsl"),
)
LCUR_EVERY = {
    "local_morporkian": (
        "every ankh-morpork ten-dollar & every ankh-morpork dollar & "
        "every ankh-morpork half-dollar & every ankh-morpork ten-pence & "
        "every ankh-morpork penny & every ankh-morpork pence & "
        "every ankh-morpork royal & every ankh-morpork crown"
    ),
    "local_agatean": (
        "every agatean empire ten-rhinu & every agatean empire rhinu & "
        "every agatean empire rhinus & every agatean empire half-rhinu & "
        "every agatean empire half-rhinus & every agatean empire quarter-rhinu & "
        "every agatean empire quarter-rhinus & every agatean empire saveloy-rhinu & "
        "every agatean empire saveloy-rhinus & every agatean saveloy"
    ),
    "local_lancre": (
        "every lancre crown & every lancre shilling & every lancre sixpence & "
        "every lancre thruppence & every lancre tuppence & every lancre penny & "
        "every lancre pence & every lancre ha'penny & every lancre half-penny & "
        "every lancre farthing"
    ),
    "local_ephebe": (
        "every ephebian derechmus & every ephebian derechmi & "
        "every ephebian hemiobolus & every ephebian hemioboli & "
        "every ephebian obolus & every ephebian oboli & every ephebian obol"
    ),
    "local_djelibeybi": (
        "every djelian talent & every djelian talents & every djelian toon & "
        "every djelian toons & every djelian tooni"
    ),
    "local_sto_lat": "every sto-lat ten-pence & every sto-lat penny & every sto-lat pence",
}


def reset_step(name: str) -> bool:
    """True when the Reset tab leaves this task ticked. Missing file means run it."""
    try:
        data = json.loads(RESET_STEPS_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return RESET_STEP_DEFAULTS.get(name, True)
    if not isinstance(data, dict):
        return RESET_STEP_DEFAULTS.get(name, True)
    if name in data:
        return bool(data.get(name))
    old = {
        "except_morporkian": "vault_morporkian",
        "except_agatean": "vault_agatean",
        "except_lancre": "vault_lancre",
        "except_ephebe": "vault_ephebe",
        "except_djelibeybi": "vault_djelibeybi",
        "except_sto_lat": "vault_sto_lat",
    }
    if name in old and old[name] in data:
        return not bool(data.get(old[name]))
    return RESET_STEP_DEFAULTS.get(name, True)

GET_TRIES = 400
SEW_TRIES = 4
UNBURDEN_TRIES = 20
COIN_BATCHES = {
    "half-dollars": (40, 20, 10, 5, 1),
    "ten-pence": (40, 20, 10, 5, 1),
    "pence": (200, 100, 40, 20, 10, 5, 1),
}


def reply_text(cmd: str, timeout: float = 40) -> str:
    return h.plain(h.send(cmd, timeout=timeout))


def coin_get(count: int, label: str) -> str:
    """Singular pence is penny, and one half-dollar is not half-dollars."""
    if label == "pence" and count == 1:
        name = "penny"
    elif label == "half-dollars" and count == 1:
        name = "half-dollar"
    else:
        name = label
    return f"get {count} {name} from bp"


def backpack_listing() -> str:
    return reply_text("l bp", timeout=25)


def backpack_empty(listing: str | None = None) -> bool:
    """An empty backpack lists the pockets, then open, with no contents line."""
    text = backpack_listing() if listing is None else listing
    low = text.lower()
    if "it contains:" in low or "full with:" in low:
        return False
    return "side pockets" in low and ("it is open" in low or "it is closed" in low)


def backpack_has_money(listing: str) -> bool:
    """True when the backpack listing names coins. A penny whistle is not money."""
    low = " ".join(listing.lower().split())
    if "it contains:" in low:
        contents = low.split("it contains:", 1)[1]
    elif "full with:" in low:
        contents = low.split("full with:", 1)[1]
    else:
        return False
    contents = contents.replace("penny whistle", "")
    coins = (
        "half-dollar",
        "ten-pence",
        "ten-dollar",
        "dollar",
        "pence",
        "penny",
        "royal",
        "rhinu",
    )
    return any(word in contents for word in coins)


def backpack_has(label: str, listing: str) -> bool:
    low = listing.lower()
    if label == "pence":
        low = low.replace("ten-pence", "")
        return "pence" in low or "penny" in low
    if label == "half-dollars":
        return "half-dollar" in low
    return label in low or label.rstrip("s") in low


def get_coin_batch(label: str) -> None:
    """Get one shrapnel denomination until the backpack has none left."""
    sizes = COIN_BATCHES[label]
    size_i = 0
    for _ in range(GET_TRIES):
        count = sizes[size_i]
        reply = reply_text(coin_get(count, label), timeout=25)
        print("GET", " ".join(reply.split())[-180:])
        low = reply.lower()
        missing = "cannot find" in low or "can't find" in low
        short = "there are not enough" in low
        heavy = "not strong enough" in low or "too heavy" in low
        if missing or short or heavy:
            if size_i + 1 < len(sizes):
                size_i += 1
                continue
            listing = backpack_listing()
            if backpack_has(label, listing):
                print(f"FAULT {label} still in backpack")
                raise SystemExit(2)
            return
        if "you get" not in low:
            print(f"FAULT get {label} from bp")
            raise SystemExit(2)
        if "dollar" in low and "half-dollar" not in low:
            print("FAULT got dollars")
            raise SystemExit(2)
        # A lighter pile may allow the larger batch again.
        size_i = 0
    print(f"FAULT get {label} from bp cap")
    raise SystemExit(2)


def get_shrapnel() -> None:
    """Take backpack money in one command. Do not pull coins out in increments."""
    reply = reply_text("get money from bp", timeout=25)
    print("MONEY", " ".join(reply.split())[-180:])


def train() -> None:
    try:
        hatchett_train.main()
    except SystemExit as exc:
        # Out of experience or money is the normal end of a train pass.
        if exc.code not in (0, 3, None):
            raise
        print("TRAIN stopped", exc.code)


def wait_back(label: str, before: int, timeout: float) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        text = h.plain(h.console()[before:]).lower()
        if "queued command" in text[-500:]:
            time.sleep(1)
            continue
        if hatchett_train.at_hatchett():
            time.sleep(2)
            later = h.plain(h.console()[before:]).lower()
            if "queued command" not in later[-500:] and hatchett_train.at_hatchett():
                return
        time.sleep(1)
    print(f"FAULT {label} did not return to the Trainer")
    raise SystemExit(2)


def in_smithy() -> bool:
    low = room_text().lower()
    return "huge forge" in low


def to_smithy() -> None:
    for direction in ("southwest", "southwest", "northwest"):
        print("SMITHY", direction)
        step(direction)
    reply_text("look", timeout=20)
    if not in_smithy():
        print("FAULT smithy route missed the forge")
        raise SystemExit(2)


def smithy_to_hatchett() -> None:
    for direction in ("southeast", "northeast", "northeast"):
        print("BACK", direction)
        step(direction)
    reply_text("look", timeout=20)
    if not hatchett_train.at_hatchett():
        print("FAULT smithy return missed the Trainer")
        raise SystemExit(2)


def repair_type_on(name: str, only: str | None) -> bool:
    """Reset uses the Repair tab ticks. A type Execute runs that type."""
    if only is not None:
        return only == name
    return reset_step("repair_" + name)


def forge_needed() -> bool:
    return reset_step("repair") and any(
        reset_step(name) for name in ("repair_weapons", "repair_armor", "repair_leather", "repair_cloth")
    )


def maintain(only: str | None = None) -> None:
    """Repair kept items at the guild forge, southwest, southwest, northwest from the Trainer."""
    if only is None and not forge_needed():
        print("SKIP forge")
        return
    if only is not None and only not in ("weapons", "armor", "leather", "cloth"):
        print("FAULT repair type", only)
        raise SystemExit(2)
    groups = damage_repair.refresh_damage_nicknames()
    to_smithy()
    smith = list(groups.get("smith") or [])
    weapons = [name for name in smith if name in ("sabre", "club")]
    armor = [name for name in smith if name not in ("sabre", "club")]
    if repair_type_on("weapons", only) and weapons:
        damage_repair.repair_smith({"smith": weapons})
    else:
        print("SKIP weapons" if not repair_type_on("weapons", only) else "WEAPONS none damaged")
    if repair_type_on("armor", only) and armor:
        damage_repair.repair_smith({"smith": armor})
    else:
        print("SKIP armor" if not repair_type_on("armor", only) else "ARMOR none damaged")
    here = {
        "cloth": list(groups.get("cloth") or []) if repair_type_on("cloth", only) else [],
        "leather": list(groups.get("leather") or []) if repair_type_on("leather", only) else [],
    }
    if not repair_type_on("cloth", only):
        print("SKIP cloth")
    if not repair_type_on("leather", only):
        print("SKIP leather")
    damage_repair.repair_here(here)
    smithy_to_hatchett()
    damage_repair.refresh_damage_nicknames()
    if not hatchett_train.at_hatchett():
        print("FAULT repair did not return to the Trainer")
        raise SystemExit(2)


def horse_here() -> bool:
    low = room_text().lower()
    return "blood bay horse" in low or "dobin" in low


def get_dobin_coins() -> None:
    """Take Morporkian coins back from dobin."""
    if not horse_here():
        reply_text("look", timeout=20)
    if not horse_here():
        print("COINS dobin missing")
        return
    reply = reply_text("retrieve coins from dobin", timeout=25)
    print("DOBIN", " ".join(reply.split())[-180:])
    low = reply.lower()
    if "you retrieve" in low or "you get" in low or missing(reply):
        return
    print("FAULT retrieve coins from dobin")
    raise SystemExit(2)


NEED_LINE = re.compile(
    r"^\s*(Burden|Fibre|Calories|Cleanliness|Stamina)\s+[.\s]*"
    r"([0-9]+%|Empty|Very low|Low|Moderate|High|Very high|Full)\s*$",
    re.I | re.M,
)
NEED_PCT = {
    "empty": 0,
    "very low": 10,
    "low": 25,
    "moderate": 50,
    "high": 75,
    "very high": 90,
    "full": 100,
}


def parse_mount_needs(text: str) -> dict[str, int]:
    """Need levels from assess dobin needs."""
    found = {}
    for name, raw in NEED_LINE.findall(text):
        token = raw.strip().lower()
        if token.endswith("%"):
            found[name.lower()] = int(token[:-1])
        else:
            found[name.lower()] = NEED_PCT.get(token, -1)
    return found


def feed_steps(food: str, level: int) -> list[str]:
    """Hay or oats feeds for one deficient need. Full needs no feed."""
    if level >= 100:
        return []
    if level <= 0:
        count = 4
    elif level <= 10:
        count = 3
    elif level <= 25:
        count = 2
    else:
        count = 1
    steps = ["retrieve sacks from dobin"]
    for _ in range(count):
        steps.append(f"get handful of {food} from sacks")
        steps.append(f"feed {food} to dobin")
    steps.append("stash sacks in dobin")
    return steps


def groom_steps(level: int) -> list[str]:
    """Groom only when cleanliness is below full."""
    if level >= 100:
        return []
    return [
        "retrieve grooming kit from dobin",
        "retrieve towel from dobin",
        "get pair of brown leather saddlebags from dobin",
        "get pack saddle from dobin",
        "groom dobin",
        "dress dobin with pack saddle",
        "dress dobin with saddlebags",
        "stash grooming kit in dobin",
        "stash towel in dobin",
    ]


def dgroom_for(needs: dict[str, int]) -> str:
    """Alias body with only the care dobin currently needs."""
    steps = []
    steps.extend(feed_steps("hay", needs.get("fibre", 100)))
    steps.extend(feed_steps("oats", needs.get("calories", 100)))
    steps.extend(groom_steps(needs.get("cleanliness", 100)))
    return ";".join(steps)


def care_mount() -> None:
    """Run grm to assess dobin, rewrite dgroom with the required steps, then run dgroom."""
    if not horse_here():
        reply_text("look", timeout=20)
    if not horse_here():
        print("MOUNT dobin missing")
        return
    grm = reply_text("alias grm assess dobin", timeout=20)
    print("GRM", " ".join(grm.split())[-180:])
    assessed = reply_text("grm", timeout=25)
    needs = parse_mount_needs(assessed)
    print("NEEDS", needs)
    if not needs:
        print("FAULT grm assess dobin")
        raise SystemExit(2)
    body = dgroom_for(needs)
    if not body:
        print("MOUNT nothing required")
        return
    updated = reply_text("alias dgroom " + body, timeout=20)
    print("DGROOM", " ".join(updated.split())[-180:])
    low = updated.lower()
    if "alias" not in low and "added" not in low and "changed" not in low and "left unchanged" not in low:
        print("FAULT alias dgroom")
        raise SystemExit(2)
    reply = reply_text("dgroom", timeout=180)
    print("MOUNT", " ".join(reply.split())[-180:])


def wait_sew(before: int, timeout: float) -> str:
    """Wait until the sew alias puts the needle away and the queue is quiet."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        text = h.plain(h.console()[before:])
        low = text.lower()
        if "put the small silver needle" in low and "queued command" not in low[-500:]:
            time.sleep(1.5)
            later = h.plain(h.console()[before:])
            if "queued command" not in later.lower()[-500:]:
                return later
        time.sleep(1)
    print("FAULT sew did not finish")
    raise SystemExit(2)


def room_text() -> str:
    text = h.plain(h.console())
    cut = text.lower().rfind(">> ")
    latest = text
    if cut >= 0:
        nl = text.find("\n", cut)
        latest = text[nl + 1 :] if nl >= 0 else text
    return latest


def step(direction: str) -> str:
    room = room_text()
    exits = h.exits_of(room)
    if direction != "down" and direction not in exits:
        reply_text("look", timeout=20)
        room = room_text()
        exits = h.exits_of(room)
    if direction != "down" and direction not in exits:
        print(f"FAULT {direction} not in {exits}")
        raise SystemExit(2)
    reply = reply_text(direction, timeout=25)
    low = reply.lower()
    if "what?" in low or "can't go" in low or "cannot go" in low:
        print(f"FAULT blocked {direction}")
        raise SystemExit(2)
    if "obvious exit" not in low and "iron-lined" not in low:
        reply_text("look", timeout=20)
    room = room_text()
    if direction != "down" and "obvious exit" not in room.lower() and "iron-lined" not in room.lower():
        reply_text("look", timeout=20)
        room = room_text()
    return room


def vault_step(room: str) -> str:
    """Next direction from this room toward the Barbican vault."""
    low = " ".join(room.lower().split())
    exits = h.exits_of(room)
    if "gate to the patrician" in low or "patrician's palace gate" in low:
        return "southeast"
    if "robert hatchett" in low or "entrance to the headquarters" in low:
        return "northeast"
    if "northwestern extreme of upper broadway" in low:
        return "northeast"
    if "upper broadway fork" in low:
        return "northeast"
    if "extends north and southwest" in low and "turnwise" in low:
        return "north"
    if "barbican arch" in low or "extends northwest towards the maul" in low:
        return "northwest"
    if "southeast corner of turnwise broadway and the maul" in low:
        return "north"
    if "southwestern point of the maul" in low:
        return "northeast"
    if "middle of the maul" in low or "middle of a wide road known as the maul" in low:
        return "northeast"
    if "somewhere on the maul" in low or "pain in the neck" in low:
        return "north" if "north" in exits else "east"
    if "northeastern end of the maul" in low:
        return "north"
    if "northeastern side of the maul" in low:
        return "east" if "east" in exits else "north"
    if "southwest side of the plaza of broken moons" in low:
        return "north"
    if "west side of the plaza of broken moons" in low:
        return "east"
    if "middle of the plaza of broken moons" in low:
        return "south"
    if "southwestern boundary of the plaza" in low and "east" in exits:
        return "east"
    if "somewhere in the large commercial area" in low and "south" in exits:
        return "south"
    if "weird mix of architecture" in low and "south" in exits:
        return "south"
    if "plaza of broken moons" in low and "south" in exits:
        return "south"
    if "sandelfon" in low and "southwest" in exits:
        return "southwest"
    if "opens out into the barbican plaza" in low and "west" in exits:
        return "west"
    if "barbican plaza" in low and "northwest" in exits and "down" not in exits:
        return "northwest"
    if "small wooden hatch" in low:
        return "down"
    if "street of small gods" in low and "south" in exits:
        return "south"
    if "right next to the barbican" in low and "southwest" in exits:
        return "southwest"
    if "barbican" in low and "west" in exits and "nestled" not in low and "secluded" not in low:
        return "west"
    if "nestled" in low:
        return "northwest"
    if "secluded" in low or "oasis of calm" in low:
        return "down"
    if "nella" in low:
        return "north"
    return ""


VAULT_ROUTE = (
    "northeast",
    "southeast",
    "northeast",
    "northeast",
    "north",
    "northeast",
    "down",
    "north",
)
HATCHETT_ROUTE = (
    "south",
    "up",
    "southwest",
    "south",
    "southwest",
    "southwest",
    "northwest",
    "southwest",
)


def walk_route(route: tuple[str, ...], label: str) -> None:
    """Walk a fixed route. Southwest from the Upper Broadway extreme is Widdershins."""
    for direction in route:
        reply_text("look", timeout=20)
        room = room_text().lower()
        if "northwestern extreme of upper broadway" in room and direction == "southwest":
            print("FAULT widdershins")
            raise SystemExit(2)
        print(label, direction)
        step(direction)


def to_vault() -> None:
    walk_route(VAULT_ROUTE, "VAULT")
    reply_text("look", timeout=20)
    if "iron-lined" in room_text().lower():
        print("VAULT arrived")
        return
    print("FAULT vault route missed the iron-lined room")
    raise SystemExit(2)


FOREX_NICKS = ("cashbp", "cashla", "cashep", "cashdj", "cashsl")
COIN_SOURCES = ("backpack", "satchel", "pouch", "saddlebags")
GOLD_SOURCES = ("backpack", "satchel", "pouch")


def missing(reply: str) -> bool:
    low = reply.lower()
    return "cannot find" in low or "can't find" in low or "no match" in low


def store_gold() -> None:
    """Put gold things in the vault drawer. Morporkian coin stays out.

    get gtg from satchel and get gtg from backpack do not expand the gtg
    nickname, so these commands use the words gold things.
    """
    got_any = False
    for src in GOLD_SOURCES:
        got = reply_text(f"get gold things from {src}", timeout=25)
        print("GOLD", src, " ".join(got.split())[-180:])
        if "closed" in got.lower():
            reply_text(f"open {src}", timeout=20)
            got = reply_text(f"get gold things from {src}", timeout=25)
            print("GOLD", src, " ".join(got.split())[-180:])
        if "you get" in got.lower():
            got_any = True
        elif not missing(got):
            print(f"FAULT get gold things from {src}")
            raise SystemExit(2)
    put = reply_text("put gold things in drawer", timeout=25)
    print("DRAWER", " ".join(put.split())[-180:])
    low = put.lower()
    if "you put" in low:
        return
    if missing(put) and not got_any:
        print("GOLD none carried")
        return
    print("FAULT put gold things in drawer")
    raise SystemExit(2)


def hatchett_step(room: str) -> str:
    low = " ".join(room.lower().split())
    exits = h.exits_of(room)
    if "iron-lined" in low or ("vault" in low and "south" in exits and "nella" not in low):
        return "south"
    if "nella" in low or ("cellar" in low and "up" in exits):
        return "up"
    if "secluded" in low or "oasis of calm" in low:
        return "southwest"
    if "courtyard" in low and "headquarters" in low:
        return "northeast"
    if "gate to the patrician" in low:
        return "southwest"
    if "northwestern extreme" in low:
        return "northwest"
    if "jolson" in low:
        return "west"
    if "extends northwest towards the maul" in low and "south" in exits:
        return "south"
    if "extends north and southwest" in low and "southwest" in exits:
        return "southwest"
    if "upper broadway fork" in low and "southwest" in exits:
        return "southwest"
    if "turnwise broadway" in low and "southwest" in exits and "maul" not in low:
        return "southwest"
    if "turnwise broadway" in low and "south" in exits:
        return "south"
    if "barbican arch" in low and "south" in exits:
        return "south"
    return ""


def to_hatchett() -> None:
    walk_route(HATCHETT_ROUTE, "BACK")
    reply_text("look", timeout=20)
    if hatchett_train.at_hatchett():
        print("TRAINER arrived")
        return
    print("FAULT return route missed the Trainer")
    raise SystemExit(2)


def store_forex() -> None:
    """Put coins other than Morporkian coin in the vault drawer.

    The forex nickname expands to cash nicknames, and nickname expansion is
    not recursive, so each cash nickname is stored on its own. casham stays.
    """
    for src in COIN_SOURCES:
        for nick in FOREX_NICKS:
            got = reply_text(f"get {nick} from {src}", timeout=25)
            print("FOREX", src, nick, " ".join(got.split())[-160:])
            if not missing(got) and "you get" not in got.lower():
                print(f"FAULT get {nick} from {src}")
                raise SystemExit(2)
    for nick in FOREX_NICKS:
        put = reply_text(f"put {nick} in drawer", timeout=25)
        print("FOREX", nick, " ".join(put.split())[-180:])
        low = put.lower()
        if "you put" in low or missing(put):
            continue
        if "too heavy" in low or "not strong enough" in low:
            stored = False
            for count in (10, 5, 2, 1):
                batch = reply_text(f"put {count} {nick} in drawer", timeout=25)
                print("FOREX", " ".join(batch.split())[-180:])
                blow = batch.lower()
                if "you put" in blow:
                    stored = True
                    while "you put" in reply_text(f"put {count} {nick} in drawer", timeout=25).lower():
                        pass
                    break
                if "not enough" in blow or missing(batch):
                    continue
            if stored:
                continue
        print("FAULT put forex in drawer")
        raise SystemExit(2)


def hone_sabre() -> None:
    """Hone the cavalry sabre with the vault oilstone, then put the tools back."""
    reply = reply_text("sharpen", timeout=60)
    print("HONE", " ".join(reply.split())[-220:])
    low = reply.lower()
    if "you hone" in low or "as sharp as" in low or "damage it slightly" in low:
        return
    print("FAULT hone sabre")
    raise SystemExit(2)


def drawer_bottles(listing: str) -> list[str]:
    """Bottle names from a drawer or container listing."""
    low = listing.lower()
    at = low.rfind("full with")
    marker = "full with"
    if at < 0:
        at = low.rfind("contains:")
        marker = "contains:"
    if at < 0:
        return []
    blob = listing[at + len(marker) :]
    cut = blob.find(">")
    if cut >= 0:
        blob = blob[:cut]
    if blob.startswith(":"):
        blob = blob[1:]
    blob = re.split(r"(?i)\bit is\b", blob, maxsplit=1)[0]
    names = []
    for part in re.split(r",| and ", blob):
        name = re.sub(r"^(a|an|the|some|one|two|three|four|five|six|seven|eight|nine|ten)\s+", "", part.strip(), flags=re.I)
        name = re.sub(r"^\d+\s+", "", name).strip(" .")
        if "bottle" in name.lower():
            names.append(name)
    return names


def bottle_empty(reply: str) -> bool:
    low = reply.lower()
    return "empty" in low or "nothing" in low


def refill_waterskin() -> None:
    """Refill the worn waterskin from a tea bottle in the vault drawer."""
    listing = reply_text("look in drawer", timeout=25)
    bottles = [name for name in drawer_bottles(listing) if "mustard" not in name.lower() and "lamp" not in name.lower()]
    print("BOTTLES", bottles)
    filled = False
    for name in bottles:
        got = reply_text(f"get {name} from drawer", timeout=25)
        print("BOTTLE", " ".join(got.split())[-180:])
        if "you get" not in got.lower():
            continue
        opened = reply_text(f"open {name}", timeout=20)
        print("OPEN", " ".join(opened.split())[-140:])
        shaken = reply_text(f"shake {name}", timeout=20)
        print("SHAKE", " ".join(shaken.split())[-160:])
        if bottle_empty(shaken):
            drop = reply_text(f"drop {name}", timeout=20)
            print("DROP", " ".join(drop.split())[-140:])
            continue
        skin = reply_text("shake waterskin", timeout=20)
        print("SKIN", " ".join(skin.split())[-160:])
        if "completely full" not in skin.lower():
            poured = reply_text(f"pour {name} into waterskin", timeout=25)
            print("POUR", " ".join(poured.split())[-180:])
            filled = "pour" in poured.lower() or "waterskin" in poured.lower()
        shaken = reply_text(f"shake {name}", timeout=20)
        print("SHAKE", " ".join(shaken.split())[-160:])
        if bottle_empty(shaken):
            drop = reply_text(f"drop {name}", timeout=20)
            print("DROP", " ".join(drop.split())[-140:])
        else:
            reply_text(f"close {name}", timeout=20)
            put = reply_text(f"put {name} in drawer", timeout=25)
            print("DRAWER", " ".join(put.split())[-160:])
        if filled or "completely full" in reply_text("shake waterskin", timeout=20).lower():
            return
    if not filled:
        print("REFILL no tea bottle")


def drop_empty_bottles() -> None:
    """Drop empty bottles carried or stored in the open containers."""
    names = []
    for cmd in ("inv", "look in backpack", "look satchel", "look pouch"):
        listing = reply_text(cmd, timeout=25)
        names.extend(drawer_bottles(listing))
    seen = set()
    for name in names:
        key = name.lower()
        if key in seen:
            continue
        seen.add(key)
        got = reply_text(f"get {name}", timeout=20)
        if "you get" not in got.lower() and "you are holding" not in got.lower():
            got = reply_text(f"get {name} from backpack", timeout=20)
        if "you get" not in got.lower():
            reply_text(f"get {name} from satchel", timeout=20)
        reply_text(f"open {name}", timeout=20)
        shaken = reply_text(f"shake {name}", timeout=20)
        print("EMPTY", name, " ".join(shaken.split())[-140:])
        if bottle_empty(shaken):
            drop = reply_text(f"drop {name}", timeout=20)
            print("DROP", " ".join(drop.split())[-140:])
            if "keeping" in drop.lower():
                reply_text(f"unkeep {name}", timeout=20)
                reply_text(f"drop {name}", timeout=20)


def lcur_pattern() -> str:
    """Every-coin pattern for the one selected local currency."""
    for step, _nick in LOCAL_COINS:
        if reset_step(step) and step in LCUR_EVERY:
            return LCUR_EVERY[step]
    return ""


def set_lcur() -> None:
    """Set nickname lcur from the selected Bank radio."""
    pattern = lcur_pattern()
    if not pattern:
        print("LCUR none ticked")
        return
    reply = reply_text(f"nickname {pattern} as lcur", timeout=25)
    print("LCUR", " ".join(reply.split())[-180:])
    low = reply.lower()
    if "nickname lcur" in low or "added nickname lcur" in low or "changed nickname lcur" in low or "left unchanged" in low:
        return
    print("FAULT set lcur")
    raise SystemExit(2)


def gather_money() -> None:
    """Bring carried coins into the purse."""
    for src in COIN_SOURCES:
        got = reply_text(f"get money from {src}", timeout=25)
        print("MONEY", src, " ".join(got.split())[-160:])
        if "closed" in got.lower():
            reply_text(f"open {src}", timeout=20)
            got = reply_text(f"get money from {src}", timeout=25)
            print("MONEY", src, " ".join(got.split())[-160:])


def store_except_lcur() -> None:
    """Hold local coins, put the rest of the purse in the drawer, then restore local coins."""
    set_lcur()
    gather_money()
    held = reply_text("put lcur in backpack", timeout=25)
    print("LCUR hold", " ".join(held.split())[-180:])
    put = reply_text("put money in drawer", timeout=25)
    print("DRAWER", " ".join(put.split())[-180:])
    low = put.lower()
    money = reply_text("money", timeout=20).lower()
    leftover = "flat broke" not in money and "only moths" not in money
    if leftover and "you put" not in low and not missing(put):
        print("FAULT put money in drawer")
        raise SystemExit(2)
    back = reply_text("get money from bp", timeout=25)
    print("LCUR restore", " ".join(back.split())[-180:])


def deposit_lcur() -> None:
    """Deposit local currency. The bank needs more than 50p."""
    set_lcur()
    gather_money()
    reply = reply_text("deposit lcur money", timeout=25)
    print("DEPOSIT", " ".join(reply.split())[-180:])
    low = reply.lower()
    if (
        "you give the teller" in low
        or "you deposit" in low
        or "too small" in low
        or missing(reply)
        or "doesn't describe" in low
        or "flat broke" in low
    ):
        return
    print("FAULT deposit lcur money")
    raise SystemExit(2)


def store_currency(nick: str) -> None:
    """Put one cash nickname in the vault drawer."""
    for src in COIN_SOURCES:
        got = reply_text(f"get {nick} from {src}", timeout=25)
        print("COIN", src, nick, " ".join(got.split())[-160:])
        if not missing(got) and "you get" not in got.lower():
            print(f"FAULT get {nick} from {src}")
            raise SystemExit(2)
    put = reply_text(f"put {nick} in drawer", timeout=25)
    print("COIN", nick, " ".join(put.split())[-180:])
    low = put.lower()
    if "you put" in low or missing(put):
        return
    print(f"FAULT put {nick} in drawer")
    raise SystemExit(2)


def vault_chores() -> None:
    """In the iron vault: store gold and coins, hone, refill, drop empties."""
    store_gold()
    refill_waterskin()
    hone_sabre()
    store_except_lcur()
    drop_empty_bottles()
    reply_text("look in drawer", timeout=25)


def vault_needed() -> bool:
    try:
        data = json.loads(RESET_STEPS_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return True
    if isinstance(data, dict) and "vault" in data:
        return bool(data.get("vault"))
    return any(reset_step(name) for name in ("gold", "hone", "waterskin", "bottles", "vault_except_local"))


def vault_gold() -> None:
    if not vault_needed():
        print("SKIP vault")
        return
    to_vault()
    vault_chores()
    to_hatchett()
    if not hatchett_train.at_hatchett():
        print("FAULT vault trip did not return to the Trainer")
        raise SystemExit(2)


def in_bank() -> bool:
    low = room_text().lower()
    return "uncomfortable couches" in low or "banks everywhere" in low


def walk_dirs(directions: tuple[str, ...]) -> None:
    for direction in directions:
        step(direction)


def purse_count(inv: str, pattern: str) -> int:
    match = re.search(pattern, inv.lower())
    if not match:
        return 0
    word = match.group(1)
    if word in ("one", "a", "an"):
        return 1
    return int(word)


def deposit_shrapnel() -> None:
    """Deposit every Ankh-Morpork coin batch worth more than $1."""
    inv = " ".join(reply_text("inv", timeout=25).lower().split())
    batches = (
        ("ten-dollars", purse_count(inv, r"(\d+|one) ankh-morpork ten-dollars?"), 1000),
        ("dollars", purse_count(inv, r"(\d+|one) ankh-morpork dollars?"), 100),
        ("half-dollars", purse_count(inv, r"(\d+|one) ankh-morpork half-dollars?"), 50),
        ("ten-pence", purse_count(inv, r"(\d+|one) ankh-morpork ten-pence"), 10),
        ("pence", purse_count(inv, r"(\d+|one) ankh-morpork (?:pence|penny)"), 1),
    )
    for name, count, unit in batches:
        if count <= 0 or count * unit <= 100:
            if count > 0:
                print(f"SKIP deposit {count} {name}: not more than $1")
            continue
        reply = reply_text(f"deposit {count} {name}", timeout=25)
        print("DEPOSIT", " ".join(reply.split())[-180:])
        low = reply.lower()
        if "you give the teller" in low or "too small" in low:
            continue
        print("FAULT deposit shrapnel")
        raise SystemExit(2)


def get_pennies_for_deposit() -> bool:
    """Get backpack money in one command. Return False when none remains."""
    reply = reply_text("get money from bp", timeout=25)
    print("MONEY", " ".join(reply.split())[-180:])
    low = reply.lower()
    if "you get" in low:
        return True
    if "cannot find" in low or "can't find" in low or "no match" in low:
        return False
    print("FAULT get money from bp")
    raise SystemExit(2)


def purse_needs_deposit() -> bool:
    """True when purse shrapnel batches are each worth more than $1."""
    inv = " ".join(reply_text("inv", timeout=25).lower().split())
    batches = (
        (purse_count(inv, r"(\d+|one) ankh-morpork ten-dollars?"), 1000),
        (purse_count(inv, r"(\d+|one) ankh-morpork dollars?"), 100),
        (purse_count(inv, r"(\d+|one) ankh-morpork half-dollars?"), 50),
        (purse_count(inv, r"(\d+|one) ankh-morpork ten-pence"), 10),
        (purse_count(inv, r"(\d+|one) ankh-morpork (?:pence|penny)"), 1),
    )
    return any(count * unit > 100 for count, unit in batches)


def bank_deposit_pass() -> None:
    """At Bing's Bank, take any backpack money and deposit purse shrapnel."""
    if not in_bank():
        reply_text("look", timeout=20)
    if not in_bank():
        print("FAULT not in Bing's Bank")
        raise SystemExit(2)
    get_pennies_for_deposit()
    deposit_shrapnel()


def deposit_purse_shrapnel() -> None:
    """Deposit every Ankh-Morpork coin after training and maintenance."""
    walk_dirs(("northeast", "southeast", "southeast", "northeast"))
    if not in_bank():
        reply_text("look", timeout=20)
    if not in_bank():
        print("FAULT not in Bing's Bank")
        raise SystemExit(2)
    deposit_shrapnel()
    walk_dirs(("southwest", "northwest", "northwest", "southwest"))
    reply_text("look", timeout=20)
    if not hatchett_train.at_hatchett():
        print("FAULT shrapnel deposit did not return to the Trainer")
        raise SystemExit(2)


def bank_needed() -> bool:
    return reset_step("deposit_local") and any(reset_step(step) for step, _nick in LOCAL_COINS)


def deposit_foreign(nick: str) -> None:
    """Deposit one foreign cash nickname if the bank accepts it."""
    reply = reply_text(f"deposit {nick}", timeout=25)
    print("DEPOSIT", nick, " ".join(reply.split())[-180:])
    low = reply.lower()
    if "you give the teller" in low or "you deposit" in low or missing(reply) or "too small" in low:
        return
    print("BANK refused", nick)


def unburden() -> None:
    """One bank trip for the ticked coin deposits."""
    if not bank_needed():
        print("SKIP bank")
        return
    walk_dirs(("northeast", "southeast", "southeast", "northeast"))
    if not in_bank():
        reply_text("look", timeout=20)
    if not in_bank():
        print("FAULT not in Bing's Bank")
        raise SystemExit(2)
    if not reset_step("deposit_local"):
        print("SKIP deposit local")
    else:
        deposit_lcur()
    walk_dirs(("southwest", "northwest", "northwest", "southwest"))
    reply_text("look", timeout=20)
    if not hatchett_train.at_hatchett():
        print("FAULT bank trip did not return to the Trainer")
        raise SystemExit(2)
    print("BANK done")


def main() -> None:
    if not hatchett_train.at_hatchett():
        print("FAULT not at the Trainer")
        raise SystemExit(2)
    print("RESET start")
    if reset_step("coins_dobin"):
        get_dobin_coins()
    else:
        print("SKIP coins dobin")
    if "--no-train" in sys.argv or not reset_step("train"):
        print("SKIP train, keep xp")
    else:
        train()
        if not hatchett_train.at_hatchett():
            print("FAULT left the Trainer during training")
            raise SystemExit(2)
    if reset_step("mount"):
        care_mount()
    else:
        print("SKIP mount")
    # Hover text is refreshed only after the skill advances.
    if reset_step("stats"):
        h.refresh_hover_panels()
    maintain()
    vault_gold()
    unburden()
    if reset_step("stats"):
        h.refresh_hover_panels()
    print("DONE reset")


if __name__ == "__main__":
    main()
    sys.exit(0)
