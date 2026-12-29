"""Reset after a planned hunt that ends at the Trainer.

Area hunts do not use this routine.
Order: retcoin, train until experience runs out, mount, repair every damaged kept item, deposit purse coins at the bank, withdraw the vault fee, then vault gold things and purse coins.
A later hunt count or keep-going request starts the planned hunt again.
The Reset tab tickboxes in reset-steps.json choose which of those tasks run.
"""
import json
import re
import sys
import time
from pathlib import Path

import damage_repair
import daftjunk_minimap
import hatchett_train
import hunt_loop as h
import quow_map
import reset_routes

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
    "auto_reset": False,
    "logoff_after_reset": False,
    "repeat_hunt": False,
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


def at_trainer() -> bool:
    """True at the selected warrior trainer."""
    trainer = reset_routes.trainer_routes()
    if trainer.get("id") == "palace-guard":
        return hatchett_train.at_hatchett()
    room = " ".join(room_text().lower().split())
    phrases = trainer.get("trainer_here") or []
    return any(str(phrase).lower() in room for phrase in phrases)


def in_smithy() -> bool:
    low = " ".join(room_text().lower().split())
    if "outside" in low and "smithy" in low and "forge" not in low:
        return False
    phrases = (reset_routes.city_routes().get("smithy") or {}).get("here") or []
    if any(str(phrase).lower() in low for phrase in phrases):
        return True
    return "huge forge" in low or "smithy" in low or " forge" in low or low.startswith("forge")


def walk_city(steps: list[str], label: str) -> None:
    for direction in steps:
        print(label, direction)
        special = direction not in (
            "north", "south", "east", "west",
            "northeast", "northwest", "southeast", "southwest",
            "up", "down",
        )
        step(direction, allow_unprinted=special or direction in ("up", "down"))


def to_smithy() -> None:
    if in_smithy():
        print("SMITHY here")
        return
    route = reset_routes.leg("smithy", "to")
    if not route:
        print("FAULT no smithy route for this city")
        raise SystemExit(2)
    walk_city(route, "SMITHY")
    reply_text("look", timeout=20)
    if not in_smithy():
        print("FAULT smithy route missed the forge")
        raise SystemExit(2)


def smithy_to_hatchett() -> None:
    route = reset_routes.leg("smithy", "back")
    if not route:
        print("FAULT no smithy return for this city")
        raise SystemExit(2)
    walk_city(route, "BACK")
    reply_text("look", timeout=20)
    if not at_trainer():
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


def maintain(only: str | None = None, walk: bool = True) -> None:
    """Repair kept items. Reset walks to the smithy. A Repair button stays here."""
    if only is None and not forge_needed():
        print("SKIP forge")
        return
    if only is not None and only not in ("weapons", "armor", "leather", "cloth"):
        print("FAULT repair type", only)
        raise SystemExit(2)
    groups = damage_repair.refresh_damage_nicknames()
    smith = list(groups.get("smith") or [])
    weapons = [name for name in smith if name in ("sabre", "club")]
    armor = [name for name in smith if name not in ("sabre", "club")]
    smith_needed = (
        (repair_type_on("weapons", only) and weapons)
        or (repair_type_on("armor", only) and armor)
    )
    if walk:
        to_smithy()
    elif smith_needed and not in_smithy():
        reply_text("look", timeout=20)
        if not in_smithy():
            print("FAULT not at the smithy")
            raise SystemExit(2)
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
    if walk:
        smithy_to_hatchett()
    damage_repair.refresh_damage_nicknames()
    if walk and not at_trainer():
        print("FAULT repair did not return to the Trainer")
        raise SystemExit(2)


def horse_here() -> bool:
    # Room looks wrap, so "blood bay horse" can split across two lines.
    low = " ".join(room_text().lower().split())
    return "blood bay horse" in low or "dobin" in low or "losthorse" in low


def get_dobin_coins() -> None:
    """Take every coin back with retcoin. The alias names the coin carrier."""
    if not horse_here():
        reply_text("look", timeout=20)
    if not horse_here():
        print("COINS carrier missing")
        return
    for _ in range(6):
        reply = reply_text("retcoin", timeout=25)
        print("RETCOIN", " ".join(reply.split())[-180:])
        low = reply.lower()
        if "kicked" in low:
            continue
        if "you retrieve" in low or "you get" in low or missing(reply):
            return
        print("FAULT retcoin")
        raise SystemExit(2)
    print("FAULT retcoin")
    raise SystemExit(2)


NEED_LINE = re.compile(
    r"^\s*(Burden|Fibre|Calories|Cleanliness|Stamina)\s+[.\s]*"
    r"(~?[0-9]+%|Empty|Very low|Low|Moderate|High|Very high|Full)\s*$",
    re.I | re.M,
)
# vittle 3 hay becomes the alias vittle3hay. vittle hay becomes vittlehay.
VITTLE_ALIAS = "vittle$1$$2$"
VITTLE_FOODS = ("hay", "oats")
VITTLE_MAX = 5
HANDFUL_GAIN = 20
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
        token = raw.strip().lower().lstrip("~")
        if token.endswith("%"):
            found[name.lower()] = int(token[:-1])
        else:
            found[name.lower()] = NEED_PCT.get(token, -1)
    return found


def handfuls_needed(level: int) -> int:
    """Handfuls to bring an assessed need up to full. One handful is 20%."""
    if level >= 100:
        return 0
    missing = 100 - max(level, 0)
    return min(VITTLE_MAX, (missing + HANDFUL_GAIN - 1) // HANDFUL_GAIN)


def vittle_body(count: int, food: str) -> str:
    """One retrieve, that many handfuls, one feed per handful, one stash."""
    unit = "handful" if count == 1 else "handfuls"
    steps = [
        "retrieve sacks from dobin",
        f"get {count} {unit} of {food} from sacks",
    ]
    steps.extend([f"feed 1 handful of {food} to dobin"] * count)
    steps.append("stash sacks in dobin")
    return ";".join(steps)


def vittle_alias_commands() -> list[str]:
    """Aliases for vittle hay and vittle 3 hay. Feed stays one handful at a time."""
    commands = ["alias vittle " + VITTLE_ALIAS]
    for food in VITTLE_FOODS:
        commands.append(f"alias vittle{food} " + vittle_body(1, food))
        for count in range(1, VITTLE_MAX + 1):
            commands.append(f"alias vittle{count}{food} " + vittle_body(count, food))
    return commands


def feed_steps(food: str, level: int) -> list[str]:
    """One vittle call with enough handfuls for the assessed need."""
    count = handfuls_needed(level)
    if count <= 0:
        return []
    # The raw feed command stays free for direct use.
    return [f"vittle {count} {food}"]


def groom_steps(level: int) -> list[str]:
    """Groom only when cleanliness is below full."""
    if level >= 100:
        return []
    return [
        "retrieve grooming kit from dobin",
        "retrieve towel from dobin",
        "get pair of brown leather saddlebags from dobin",
        "get pack saddle from dobin",
        "get pack saddle",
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


def alias_changed(reply: str) -> bool:
    low = reply.lower()
    return "alias" in low or "added" in low or "changed" in low or "left unchanged" in low


def store_dgroom(needs: dict[str, int]) -> str:
    """Write dgroom from this assess only. Do not pre-roll care steps."""
    body = dgroom_for(needs) or "assess dobin"
    updated = reply_text("alias dgroom " + body, timeout=20)
    print("DGROOM", " ".join(updated.split())[-180:])
    if not alias_changed(updated):
        print("FAULT alias dgroom")
        raise SystemExit(2)
    return body


def care_mount() -> None:
    """Assess dobin, rewrite dgroom from that assess, then run dgroom."""
    if not horse_here():
        reply_text("look", timeout=20)
    if not horse_here():
        print("MOUNT dobin missing")
        return
    # Assess first. The handful aliases already exist; only dgroom is rewritten.
    assessed = reply_text("assess dobin", timeout=25)
    needs = parse_mount_needs(assessed)
    print("NEEDS", needs)
    if not needs:
        print("FAULT assess dobin")
        raise SystemExit(2)
    body = store_dgroom(needs)
    if body == "assess dobin":
        print("MOUNT nothing required")
        return
    reply = reply_text("dgroom", timeout=240)
    print("MOUNT", " ".join(reply.split())[-180:])
    assessed = reply_text("assess dobin", timeout=25)
    needs = parse_mount_needs(assessed)
    print("NEEDS", needs)
    if needs:
        store_dgroom(needs)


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
    # The whole console is tens of megabytes. The current room is in the tail.
    text = h.plain(h.console_tail())
    cut = text.lower().rfind(">> ")
    latest = text
    if cut >= 0:
        nl = text.find("\n", cut)
        latest = text[nl + 1 :] if nl >= 0 else text
    return latest


def room_ready(room: str) -> bool:
    low = room.lower()
    return "obvious exit" in low or in_vault(room) or "hatch" in low


def step(direction: str, allow_unprinted: bool = False) -> str:
    room = room_text()
    exits = h.exits_of(room)
    if direction not in exits:
        reply_text("look", timeout=20)
        room = room_text()
        exits = h.exits_of(room)
    if direction not in exits and not allow_unprinted and not (
        direction == "down" and "hatch" in room.lower()
    ):
        print(f"FAULT {direction} not in {exits}")
        raise SystemExit(2)
    reply = reply_text(direction, timeout=25)
    low = reply.lower()
    if "closed" in low and "you open" not in low:
        reply_text(f"open {direction} door", timeout=20)
        reply = reply_text(direction, timeout=25)
        low = reply.lower()
    if vault_queued(low):
        reply = wait_vault_turn(direction)
        low = reply.lower()
    if no_vault_account(low):
        print("FAULT no vault account")
        raise SystemExit(2)
    if "what?" in low or "can't go" in low or "cannot go" in low:
        print(f"FAULT blocked {direction}")
        raise SystemExit(2)
    if not room_ready(reply):
        reply_text("look", timeout=20)
    room = room_text()
    if not room_ready(room):
        reply_text("look", timeout=20)
        room = room_text()
    return room


# City maps that share a vault. Palace Guard and other Ankh interiors count as Ankh.
VAULTS = (
    {
        "id": "nella",
        "maps": {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 51, 61},
        "keeper": "53da665ea8ddaf7cf38287d1343d92963f3f1b98",
        "interior": "7a7f49079aaec52c07942b59c7f04f0666ac408f",
        "enter": "north",
        "leave": "up",
        "store": "drawer",
    },
    {
        "id": "jonas",
        "maps": {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 51, 61},
        "keeper": "66cdb7f0e0fd006c472e00abf2fb23348bb74337",
        "interior": "c06e6c2965bd51133521c4b01152ce318faa278e",
        "enter": "northeast",
        "leave": "southwest",
        "store": "hole",
    },
    {
        "id": "genua",
        "maps": {27, 28},
        "keeper": "8a72343467394f736496ccb4a57f7677b415d343",
        "interior": "307eabe1818ea198a55c0d77ece38980981e2d57",
        "enter": "north",
        "leave": "west",
        "store": "locker",
    },
    {
        "id": "ephebe",
        "maps": {25, 26, 60},
        "keeper": "e288fce19a9b035da849f51068f8275bb8bbf4d3",
        "interior": "c8a700322a3b99bd962dc06b407273d46642a834",
        "enter": "east",
        "leave": "up",
        "store": "",
    },
    {
        "id": "djb",
        "maps": {23, 24},
        "keeper": "acd14c92321f105eca84332ecff9b079793c119e",
        "interior": "e1c6879478d02977a3899909d5eab754c113fe4b",
        "enter": "north",
        "leave": "south",
        "store": "",
    },
    {
        "id": "oc",
        "maps": {38},
        "keeper": "45dd7137eb813c46ba1e27be3bf7961915453f7e",
        "interior": "7d1998042cb4cd448c670154c2084d8c0a166924",
        "enter": "east",
        "leave": "west",
        "store": "",
    },
    {
        "id": "bp",
        "maps": {17, 18, 19, 20, 52},
        "keeper": "373199e9b971c08e260c14e102545bdef21e9b13",
        "interior": "",
        "enter": "west",
        "leave": "south",
        "store": "",
    },
)
VAULT_BOX = "vault"
VAULT_HOME = ""
VAULT_INSIDE = False
STORE_NOUNS = ("drawer", "hole", "locker", "vault", "crate", "box", "chest", "safe")


def in_vault(room: str = "") -> bool:
    """True when the current look is a player vault interior."""
    low = " ".join((room or room_text()).lower().split())
    if "iron-lined" in low and "drawer" in low:
        return True
    if "cubby hole" in low or "many small metal doors" in low:
        return True
    if "steel locker" in low or ("square stone" in low and "locker" in low):
        return True
    if "octiron-lined" in low:
        return True
    if "inside the vault" in low:
        return True
    return False


def vault_queued(low: str) -> bool:
    return (
        "intercepts you" in low
        or "using the facility" in low
        or "someone is using" in low
        or ("costs" in low and "facility" in low)
    )


def no_vault_account(low: str) -> bool:
    return (
        "don't have an account" in low
        or "do not have an account" in low
        or "no account" in low
        or "apply for an account" in low
    )


def wait_vault_turn(direction: str) -> str:
    """Wait until the keeper calls this turn, then enter."""
    deadline = time.time() + 120
    while time.time() < deadline:
        text = h.plain(h.console_tail()).lower()
        if "your turn" in text or "go on in" in text:
            return reply_text(direction, timeout=25)
        time.sleep(2)
    print("FAULT vault queue")
    raise SystemExit(2)


def current_fix() -> dict:
    text = h.console()
    fix = daftjunk_minimap.locate(text)
    if not fix.get("room_id"):
        fix = daftjunk_minimap.locate(text)
    return fix


def vault_by_id(vault_id: str) -> dict:
    for vault in VAULTS:
        if vault["id"] == vault_id:
            return vault
    return VAULTS[0]


def at_vault_interior(vault: dict | None = None) -> bool:
    """True in a vault interior, including rooms whose look is still unmapped."""
    if in_vault():
        return True
    room_id = current_fix().get("room_id") or ""
    if vault and vault.get("interior") and room_id == vault["interior"]:
        return True
    return any(item.get("interior") and room_id == item["interior"] for item in VAULTS)


def vault_here() -> dict | None:
    """Vault whose interior or keeper matches the current look or map fix."""
    room = " ".join(room_text().lower().split())
    if in_vault(room):
        if "iron-lined" in room or "nella" in room:
            return vault_by_id("nella")
        if "cubby hole" in room or "jonas" in room:
            return vault_by_id("jonas")
        if "steel locker" in room or "philip" in room:
            return vault_by_id("genua")
        if "octiron-lined" in room or "nostos" in room:
            return vault_by_id("ephebe")
        if "thella" in room:
            return vault_by_id("djb")
        if "will" in room:
            return vault_by_id("oc")
        if "free sitting" in room:
            return vault_by_id("bp")
    fix = current_fix()
    room_id = fix.get("room_id") or ""
    for vault in VAULTS:
        if room_id and room_id in (vault["keeper"], vault["interior"]):
            return vault
    if "nella" in room:
        return vault_by_id("nella")
    if "jonas" in room:
        return vault_by_id("jonas")
    if "philip legrande" in room or "safety deposit" in room:
        return vault_by_id("genua")
    if "nostos" in room or "strongroom" in room:
        return vault_by_id("ephebe")
    if "thella" in room:
        return vault_by_id("djb")
    if "will is standing" in room or "office in ohulan" in room:
        return vault_by_id("oc")
    if "free sitting" in room:
        return vault_by_id("bp")
    return None


def nearest_vault(start_id: str, map_id: int | None) -> dict:
    """Nearest vault in this city, or the nearest reachable vault."""
    quow_map.load()
    city = [vault for vault in VAULTS if map_id in vault["maps"]]
    pool = city or list(VAULTS)
    best = None
    best_len = None
    for vault in pool:
        dest = vault["interior"] or vault["keeper"]
        path = quow_map.shortest_path(start_id, dest)
        if path is None and vault["interior"]:
            path = quow_map.shortest_path(start_id, vault["keeper"])
        if path is None:
            continue
        if best is None or len(path) < best_len:
            best = vault
            best_len = len(path)
    if best is None:
        print("FAULT no vault path")
        raise SystemExit(2)
    return best


def walk_path(path: list[str], label: str) -> None:
    for direction in path:
        print(label, direction)
        step(direction, allow_unprinted=direction in ("down", "up"))


def enter_vault(vault: dict) -> None:
    """Enter the vault from the keeper room, waiting if the facility is busy."""
    if at_vault_interior(vault):
        return
    direction = vault["enter"]
    reply_text("look", timeout=20)
    exits = h.exits_of(room_text())
    order = [direction] + [item for item in exits if item not in (direction, vault.get("leave"))]
    for item in order:
        print("VAULT enter", item)
        step(item, allow_unprinted=item == direction)
        if at_vault_interior(vault):
            return
        if vault["id"] == "bp":
            try:
                detect_vault_box()
                return
            except SystemExit:
                pass
        if item != direction:
            back = quow_map.reverse_exit(item)
            if back and back in h.exits_of(room_text()):
                step(back, allow_unprinted=True)
    print("FAULT vault entry missed the interior")
    raise SystemExit(2)


def detect_vault_box() -> str:
    """Storage noun for the vault interior, from the look or a container look."""
    global VAULT_BOX
    room = " ".join(room_text().lower().split())
    guess = ""
    if "cubby hole" in room:
        guess = "hole"
    elif "steel locker" in room or "locker" in room:
        guess = "locker"
    elif "drawer" in room:
        guess = "drawer"
    order = []
    if guess:
        order.append(guess)
    order.extend(noun for noun in STORE_NOUNS if noun not in order)
    for noun in order:
        listing = reply_text(f"look in {noun}", timeout=25)
        low = listing.lower()
        if missing(listing) or "what?" in low:
            continue
        VAULT_BOX = noun
        print("VAULT box", noun)
        return noun
    print("FAULT vault container")
    raise SystemExit(2)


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
    """Walk to the nearest vault in this city and enter it."""
    global VAULT_HOME
    global VAULT_INSIDE
    reply_text("look", timeout=20)
    if at_vault_interior():
        print("VAULT arrived")
        detect_vault_box()
        VAULT_INSIDE = True
        return
    fix = current_fix()
    start_id = fix.get("room_id") or ""
    if not start_id:
        print("FAULT no map fix for vault walk")
        raise SystemExit(2)
    if not VAULT_HOME:
        VAULT_HOME = start_id
    place = quow_map.place_of(start_id) or {}
    vault = vault_here() or nearest_vault(start_id, place.get("map_id"))
    print("VAULT", vault["id"])
    dest = vault["interior"] or vault["keeper"]
    path = quow_map.shortest_path(start_id, dest)
    if path is None:
        path = quow_map.shortest_path(start_id, vault["keeper"])
    if path is None:
        print("FAULT no path to vault", vault["id"])
        raise SystemExit(2)
    walk_path(path, "VAULT")
    reply_text("look", timeout=20)
    if not at_vault_interior(vault):
        enter_vault(vault)
    if not at_vault_interior(vault):
        # Bes Pelargic's interior is not on the Quow graph. A successful
        # container look is enough to treat the room as the vault.
        try:
            detect_vault_box()
        except SystemExit:
            print("FAULT vault route missed the interior")
            raise
    if not at_vault_interior(vault) and VAULT_BOX == "vault":
        print("FAULT vault route missed the interior")
        raise SystemExit(2)
    print("VAULT arrived")
    detect_vault_box()
    VAULT_INSIDE = True


def from_vault() -> None:
    """Leave the vault and walk back to the room where the trip started."""
    global VAULT_INSIDE
    reply_text("look", timeout=20)
    if VAULT_INSIDE or at_vault_interior():
        exits = h.exits_of(room_text())
        if not exits:
            print("FAULT vault exit missing")
            raise SystemExit(2)
        print("BACK", exits[0])
        step(exits[0], allow_unprinted=True)
        VAULT_INSIDE = False
    home = VAULT_HOME
    if at_trainer():
        print("TRAINER arrived")
        return
    if not home:
        if reset_routes.trainer_routes().get("id") == "palace-guard":
            to_hatchett()
            return
        print("FAULT no path back from the vault")
        raise SystemExit(2)
    fix = current_fix()
    here = fix.get("room_id") or ""
    if here == home:
        # A resumed trip can start at the keeper room, not the Trainer.
        to_hatchett()
        return
    path = quow_map.shortest_path(here, home) if here else None
    if path is None:
        print("FAULT no path back from the vault")
        raise SystemExit(2)
    walk_path(path, "BACK")
    reply_text("look", timeout=20)
    back = current_fix().get("room_id") or ""
    if back != home and not at_trainer():
        print("FAULT vault trip did not return to the start")
        raise SystemExit(2)
    print("TRAINER arrived")


FOREX_NICKS = ("cashbp", "cashla", "cashep", "cashdj", "cashsl")
COIN_SOURCES = ("bp", "sa", "pouch", "saddlebags")
GOLD_SOURCES = ("bp", "sa", "pouch")


def missing(reply: str) -> bool:
    low = reply.lower()
    return "cannot find" in low or "can't find" in low or "no match" in low


def store_gold() -> None:
    """Put gold things in the vault container. Local coin stays out.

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
    put = reply_text(f"put gold things in {VAULT_BOX}", timeout=25)
    print("VAULT", " ".join(put.split())[-180:])
    low = put.lower()
    if "you put" in low:
        return
    if missing(put) and not got_any:
        print("GOLD none carried")
        return
    print(f"FAULT put gold things in {VAULT_BOX}")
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
    reply_text("look", timeout=20)
    room = " ".join(room_text().lower().split())
    exits = h.exits_of(room_text())
    route = HATCHETT_ROUTE
    # The return route starts with south out of the vault. Nella's office is
    # already outside, and its exits are up and north.
    if "iron-lined" not in room and "nella" in room and "up" in exits:
        route = HATCHETT_ROUTE[1:]
    walk_route(route, "BACK")
    reply_text("look", timeout=20)
    if hatchett_train.at_hatchett():
        print("TRAINER arrived")
        return
    print("FAULT return route missed the Trainer")
    raise SystemExit(2)


def store_forex() -> None:
    """Put purse coins other than Morporkian coin in the vault container.

    The forex nickname expands to cash nicknames, and nickname expansion is
    not recursive, so each cash nickname is stored on its own. casham stays.
    Coins in the backpack, satchel, pouch, and saddlebags stay there.
    """
    for nick in FOREX_NICKS:
        put = reply_text(f"put {nick} in {VAULT_BOX}", timeout=25)
        print("FOREX", nick, " ".join(put.split())[-180:])
        low = put.lower()
        if "you put" in low or missing(put):
            continue
        if "too heavy" in low or "not strong enough" in low:
            stored = False
            for count in (10, 5, 2, 1):
                batch = reply_text(f"put {count} {nick} in {VAULT_BOX}", timeout=25)
                print("FOREX", " ".join(batch.split())[-180:])
                blow = batch.lower()
                if "you put" in blow:
                    stored = True
                    while "you put" in reply_text(f"put {count} {nick} in {VAULT_BOX}", timeout=25).lower():
                        pass
                    break
                if "not enough" in blow or missing(batch):
                    continue
            if stored:
                continue
        print("FAULT put forex in vault")
        raise SystemExit(2)


def hone_sabre() -> None:
    """Hone the cavalry sabre with the vault oilstone, then put the tools back."""
    reply = reply_text("sharpen", timeout=90)
    print("HONE", " ".join(reply.split())[-220:])
    low = reply.lower()
    if "you hone" not in low and "as sharp as" not in low and "damage it slightly" not in low:
        # The alias can finish after the first prompt. Use the live console.
        low = h.plain(h.console_tail()).lower()
    if "you hone" in low or "as sharp as" in low or "damage it slightly" in low:
        return
    if missing(reply) or "cannot find" in low or "can't find" in low:
        print("SKIP hone")
        return
    print("FAULT hone sabre")
    raise SystemExit(2)


_BOTTLE_COUNTS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
}


def drawer_bottles(listing: str) -> list[str]:
    """Bottle names from a drawer or container listing, one entry per bottle."""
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
        raw = part.strip()
        count = 1
        counted = re.match(
            r"^(?:(\d+)|(one|two|three|four|five|six|seven|eight|nine|ten))\s+",
            raw,
            flags=re.I,
        )
        if counted:
            count = int(counted.group(1) or _BOTTLE_COUNTS[counted.group(2).lower()])
        name = re.sub(r"^(a|an|the|some|one|two|three|four|five|six|seven|eight|nine|ten)\s+", "", raw, flags=re.I)
        name = re.sub(r"^\d+\s+", "", name).strip(" .")
        if "bottle" not in name.lower():
            continue
        if count > 1 and name.lower().endswith("bottles"):
            name = name[: -len("bottles")] + "bottle"
        names.extend([name] * count)
    return names


def tea_bottle(name: str) -> bool:
    """True for a vault bottle that can refill the waterskin."""
    low = (name or "").lower()
    return "bottle" in low and "mustard" not in low and "lamp" not in low


def gotten_bottle_name(reply: str) -> str:
    """Bottle name from a successful get reply."""
    match = re.search(r"\byou get (?:a |an |the |some )?(.+?) from\b", reply or "", re.I)
    if not match:
        return ""
    return match.group(1).strip().rstrip(".")


def bottle_empty(reply: str) -> bool:
    low = reply.lower()
    return "empty" in low or "nothing" in low


def refill_waterskin() -> None:
    """Refill the worn waterskin from a tea bottle in the vault container."""
    filled = False
    for _ in range(12):
        listing = reply_text(f"look in {VAULT_BOX}", timeout=25)
        bottles = drawer_bottles(listing)
        print("BOTTLES", bottles)
        choice = 0
        for index, listed in enumerate(bottles, start=1):
            if tea_bottle(listed):
                choice = index
                break
        if not choice:
            break
        # bottle 1 is the first bottle when several bottles share the vault.
        got = reply_text(f"get bottle {choice} from {VAULT_BOX}", timeout=25)
        print("BOTTLE", choice, " ".join(got.split())[-180:])
        if "you get" not in got.lower():
            break
        name = gotten_bottle_name(got) or bottles[choice - 1]
        if not tea_bottle(name):
            reply_text(f"put {name} in {VAULT_BOX}", timeout=25)
            break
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
            put = reply_text(f"put {name} in {VAULT_BOX}", timeout=25)
            print("VAULT", " ".join(put.split())[-160:])
        if filled or "completely full" in reply_text("shake waterskin", timeout=20).lower():
            return
    if not filled:
        print("REFILL no tea bottle")


def drop_empty_bottles() -> None:
    """Drop empty bottles carried or stored in the open containers."""
    names = []
    for cmd in ("inv", "look bp", "look sa", "look pouch"):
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
            got = reply_text(f"get {name} from bp", timeout=20)
        if "you get" not in got.lower():
            reply_text(f"get {name} from sa", timeout=20)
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
    # The nickname reply can land just after a queued sharpen step finishes.
    time.sleep(1.0)
    low = h.plain(h.console_tail()).lower()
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


def retrieve_foreign_from_dobin() -> None:
    """Take coins other than local currency out of dobin before the vault store."""
    if not horse_here():
        reply_text("look", timeout=20)
    if not horse_here():
        print("COINS dobin missing")
        return
    for _ in range(6):
        reply = reply_text("retrieve coins except lcur from dobin", timeout=25)
        print("DOBIN", " ".join(reply.split())[-180:])
        low = reply.lower()
        if "kicked" in low:
            continue
        if "you retrieve" in low or "you get" in low or missing(reply):
            return
        print("FAULT retrieve coins except lcur from dobin")
        raise SystemExit(2)
    print("FAULT retrieve coins except lcur from dobin")
    raise SystemExit(2)


def store_all_coins() -> None:
    """Put purse coins in the vault. Coins in containers stay there."""
    put = reply_text(f"put coins in {VAULT_BOX}", timeout=25)
    print("VAULT", " ".join(put.split())[-180:])
    low = put.lower()
    if "you put" in low or missing(put):
        return
    money = reply_text("money", timeout=20).lower()
    if "flat broke" in money or "only moths" in money:
        return
    print(f"FAULT put coins in {VAULT_BOX}")
    raise SystemExit(2)


# Vault use fee, withdrawn after the purse deposit and before the vault trip.
VAULT_FEE_WITHDRAW = {
    "Ankh-Morpork": "withdraw 30 pence",
    "Bes Pelargic": "withdraw 50 saveloy-rhinus",
    "Genua": "withdraw 66 cents",
    "Ephebe": "withdraw 50 derechmi",
    "Djelibeybi": "withdraw 5 talona",
    "Lancre": "withdraw 10 lancre pennies",
    "Ramtops": "withdraw 10 lancre pennies",
}


def deposit_purse() -> None:
    """Deposit legal tender already in the purse. Do not take coins from containers."""
    reply = reply_text("deposit all", timeout=25)
    print("DEPOSIT", " ".join(reply.split())[-220:])
    low = reply.lower()
    if (
        "you give the teller" in low
        or "you deposit" in low
        or "too small" in low
        or "legal tender" in low
        or "nothing to deposit" in low
        or missing(reply)
        or "flat broke" in low
        or "only moths" in low
    ):
        return
    print("FAULT deposit all")
    raise SystemExit(2)


def withdraw_vault_fee() -> None:
    """Withdraw the local vault-use fee. The vault is paid on entry."""
    if not vault_needed():
        print("SKIP vault fee")
        return
    city = reset_routes.city_key()
    command = VAULT_FEE_WITHDRAW.get(city)
    if not command:
        print("FAULT no vault fee for", city)
        raise SystemExit(2)
    reply = reply_text(command, timeout=25)
    print("WITHDRAW", " ".join(reply.split())[-220:])
    low = reply.lower()
    if "you withdraw" in low:
        return
    print("FAULT", command)
    raise SystemExit(2)


def store_currency(nick: str) -> None:
    """Put one purse cash nickname in the vault container. Containers stay closed."""
    put = reply_text(f"put {nick} in {VAULT_BOX}", timeout=25)
    print("COIN", nick, " ".join(put.split())[-180:])
    low = put.lower()
    if "you put" in low or missing(put):
        return
    print(f"FAULT put {nick} in {VAULT_BOX}")
    raise SystemExit(2)


def vault_chores() -> None:
    """In the vault: store gold and purse coins, hone, refill, drop empties."""
    if VAULT_BOX == "vault":
        detect_vault_box()
    store_gold()
    refill_waterskin()
    hone_sabre()
    store_all_coins()
    drop_empty_bottles()
    reply_text(f"look in {VAULT_BOX}", timeout=25)


def vault_needed() -> bool:
    try:
        data = json.loads(RESET_STEPS_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return True
    if isinstance(data, dict) and "vault" in data:
        return bool(data.get("vault"))
    return any(reset_step(name) for name in ("gold", "hone", "waterskin", "bottles", "vault_except_local"))


def vault_gold(force: bool = False, walk: bool = True) -> None:
    global VAULT_HOME
    global VAULT_INSIDE
    if not force and not vault_needed():
        print("SKIP vault")
        return
    reply_text("look", timeout=20)
    if not walk:
        if not at_vault_interior():
            print("FAULT not in the vault")
            raise SystemExit(2)
        detect_vault_box()
        VAULT_INSIDE = True
        vault_chores()
        return
    VAULT_HOME = current_fix().get("room_id") or ""
    to_vault()
    vault_chores()
    from_vault()
    back = current_fix().get("room_id") or ""
    if VAULT_HOME and back and back != VAULT_HOME and not at_trainer():
        print("FAULT vault trip did not return to the Trainer")
        raise SystemExit(2)


def in_bank() -> bool:
    low = " ".join(room_text().lower().split())
    if "outside" in low and "bank" in low and "teller" not in low and "counter" not in low:
        return False
    phrases = (reset_routes.city_routes().get("bank") or {}).get("here") or []
    if any(str(phrase).lower() in low for phrase in phrases):
        return True
    if "uncomfortable couches" in low or "banks everywhere" in low:
        return True
    return "teller" in low and ("bank" in low or "counter" in low)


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
    """At Bing's Bank, deposit purse shrapnel only."""
    if not in_bank():
        reply_text("look", timeout=20)
    if not in_bank():
        print("FAULT not in Bing's Bank")
        raise SystemExit(2)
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


def unburden(force: bool = False, walk: bool = True) -> None:
    """One bank trip for the ticked coin deposits. A Bank button stays here."""
    if not force and not bank_needed():
        print("SKIP bank")
        return
    if walk:
        route = reset_routes.leg("bank", "to")
        if not route:
            print("FAULT no bank route for this city")
            raise SystemExit(2)
        walk_city(route, "BANK")
    if not in_bank():
        reply_text("look", timeout=20)
    if not in_bank():
        print("FAULT not in the bank")
        raise SystemExit(2)
    if not force and not reset_step("deposit_local"):
        print("SKIP deposit local")
    else:
        deposit_purse()
        withdraw_vault_fee()
    if walk:
        back = reset_routes.leg("bank", "back")
        if not back:
            print("FAULT no bank return for this city")
            raise SystemExit(2)
        walk_city(back, "BACK")
        reply_text("look", timeout=20)
        if not at_trainer():
            print("FAULT bank trip did not return to the Trainer")
            raise SystemExit(2)
    print("BANK done")


def main() -> None:
    import ritual_stall

    ritual_stall.begin("reset")
    if not at_trainer():
        print("FAULT not at the Trainer")
        raise SystemExit(2)
    print("RESET start", reset_routes.trainer_routes().get("id") or "trainer")
    get_dobin_coins()
    if "--no-train" in sys.argv or not reset_step("train"):
        print("SKIP train, keep xp")
    elif reset_routes.trainer_routes().get("id") != "palace-guard":
        print("FAULT train needs Robert Hatchett")
        raise SystemExit(2)
    else:
        train()
        if not at_trainer():
            print("FAULT left the Trainer during training")
            raise SystemExit(2)
    if reset_step("mount"):
        care_mount()
    else:
        print("SKIP mount")
    # Hover text is refreshed after training and again after maintenance.
    h.refresh_hover_panels()
    maintain()
    unburden()
    vault_gold()
    h.refresh_hover_panels()
    if reset_step("logoff_after_reset"):
        log_off()
    else:
        print("SKIP logoff")
    print("DONE reset")
    ritual_stall.finish("DONE reset")
    if reset_step("repeat_hunt") and reset_step("auto_reset") and not reset_step("logoff_after_reset"):
        repeat_last_hunt()
    else:
        print("SKIP repeat")


def repeat_last_hunt() -> None:
    """Start the last mapgo hunt or route after reset."""
    import subprocess

    path = Path(__file__).resolve().parent / "last-hunt.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        print("SKIP repeat, no last hunt")
        return
    mode = str(data.get("mode") or "")
    arg = str(data.get("arg") or "")
    if mode not in ("hunt", "route") or not arg:
        print("SKIP repeat, no last hunt")
        return
    print("REPEAT", mode, arg)
    subprocess.Popen(
        [sys.executable, "-u", str(Path(__file__).resolve().parent / "_mapgo.py"), mode, arg],
        cwd=str(Path(__file__).resolve().parent),
        creationflags=0x00000008 | 0x08000000,
    )


def log_off() -> None:
    """Quit Barleyfold after the reset rituals. Wait for the logout text."""
    mark = len(h.console())
    print("LOGOFF")
    h.send("quit", timeout=30)
    deadline = time.time() + 45
    while time.time() < deadline:
        fresh = h.plain(h.console()[mark:]).lower()
        if "do come again" in fresh or "thanks for playing" in fresh:
            print("LOGOFF done")
            return
        time.sleep(0.3)
    print("FAULT logoff did not finish")
    raise SystemExit(2)


if __name__ == "__main__":
    main()
    sys.exit(0)
