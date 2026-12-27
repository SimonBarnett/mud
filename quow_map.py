"""Place a Discworld room from Quow's room graph and map coordinates.

The Mudlet package discworldquowmaps ships Quow's database. Room xpos and
ypos are pixel positions on the matching map image. This module sends no
Discworld commands.
"""
from __future__ import annotations

import re
import sqlite3
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Official Cow Bar v4.96, 17 May 2026. Newer than the April Mudlet package.
DB_PATH = ROOT / "daftjunk" / "quow" / "cowbar" / "maps" / "_quowmap_database.db"
IMAGE_DIR = DB_PATH.parent

# map_id -> (display name, image file). From the Quow mapper package.
MAPS = {
    1: ("Ankh-Morpork", "am.png"),
    2: ("AM Assassins", "am_assassins.png"),
    3: ("AM Buildings", "am_buildings.png"),
    4: ("AM Cruets", "am_cruets.png"),
    5: ("AM Docks", "am_docks.png"),
    6: ("AM Guilds", "am_guilds.png"),
    7: ("AM Isle of Gods", "am_isle_gods.png"),
    8: ("Shades Maze", "am_shades.png"),
    9: ("Temple of Small Gods", "am_smallgods.png"),
    10: ("AM Temples", "am_temples.png"),
    11: ("AM Thieves", "am_thieves.png"),
    12: ("Unseen University", "am_uu.png"),
    13: ("AM Warriors", "am_warriors.png"),
    14: ("Pseudopolis Watch House", "am_watch_house.png"),
    15: ("Magpyr's Castle", "magpyr.png"),
    16: ("Bois", "bois.png"),
    17: ("Bes Pelargic", "bp.png"),
    18: ("BP Buildings", "bp_buildings.png"),
    19: ("BP Estates", "bp_estates.png"),
    20: ("BP Wizards", "bp_wizards.png"),
    21: ("Brown Islands", "brown_islands.png"),
    22: ("Death's Domain", "deaths_domain.png"),
    23: ("Djelibeybi", "djb.png"),
    24: ("IIL - DJB Wizards", "djb_wizards.png"),
    25: ("Ephebe", "ephebe.png"),
    26: ("Ephebe Underdocks", "ephebe_under.png"),
    27: ("Genua", "genua.png"),
    28: ("Genua Sewers", "genua_sewers.png"),
    29: ("GRFLX Caves", "grflx.png"),
    30: ("Hashishim Caves", "hashishim_caves.png"),
    31: ("Klatch Region", "klatch.png"),
    32: ("Lancre Region", "lancre_castle.png"),
    33: ("Mano Rossa", "mano_rossa.png"),
    34: ("Monks of Cool", "monks_cool.png"),
    35: ("Netherworld", "netherworld.png"),
    37: ("Pumpkin Town", "pumpkin_town.png"),
    38: ("Ramtops Regions", "ramtops.png"),
    39: ("Sto-Lat", "sl.png"),
    40: ("Academy of Artificers", "sl_aoa.png"),
    41: ("Cabbage Warehouse", "sl_cabbages.png"),
    42: ("AoA Library", "sl_library.png"),
    43: ("Sto-Lat Sewers", "sl_sewers.png"),
    44: ("Sprite Caves", "sprite_caves.png"),
    45: ("Sto Plains Region", "sto_plains.png"),
    46: ("Uberwald Region", "uberwald.png"),
    47: ("UU Library", "uu_library_full.png"),
    48: ("Klatchian Farmsteads", "farmsteads.png"),
    49: ("CTF Arena", "ctf_arena.png"),
    50: ("PK Arena", "pk_arena.png"),
    51: ("AM Post Office", "am_postoffice.png"),
    52: ("Ninja Guild", "bp_ninjas.png"),
    53: ("The Travelling Shop", "tshop.png"),
    54: ("Slippery Hollow", "slippery_hollow.png"),
    55: ("House of Magic - Creel", "creel_guild.png"),
    56: ("Special Areas", "quow_specials.png"),
    57: ("Skund Wolf Trail", "skund_wolftrails.png"),
    58: ("Medina", "medina.png"),
    59: ("Copperhead", "copperhead.png"),
    60: ("The Citadel", "ephebe_citadel.png"),
    61: ("AM Fools' Guild", "am_fools.png"),
    62: ("Thursday's Island", "thursday.png"),
    63: ("SS Unsinkable", "unsinkable.png"),
    64: ("Passage Rooms", "passages.png"),
    65: ("Skund Hedge Wizzards", "sto_hedge.png"),
    99: ("Whole Disc", "discwhole.png"),
}

COMPASS = {
    "north": "n",
    "south": "s",
    "east": "e",
    "west": "w",
    "northeast": "ne",
    "northwest": "nw",
    "southeast": "se",
    "southwest": "sw",
    "up": "u",
    "down": "d",
}
FROM_COMPASS = {short: long for long, short in COMPASS.items()}
PRINTED = tuple(COMPASS)

# Long room text does not always repeat Quow's short name.
SEEDS = (
    (("entrance to the headquarters", "palace guard"), 13, "lobby of the Palace Guard"),
    (("gate to the patrician's palace",), 1, "Patrician's Palace gate"),
    (("uncomfortable couches", "banks everywhere"), 1, "Bing's First Bank"),
    (("quaint store on filigree street",), 1, "Filigree Street General Store"),
    (("iron-lined room", "wooden drawers"), 1, "inside the vault"),
    (("nella is sitting",), 1, "Nella's vault"),
    (("filigree street between two shops",), 1, "Filigree Street between two shops"),
    (("large leatherworking tent",), 1, "Griffith Cwlyd's tannery"),
    (("huge forge sitting in the middle",), 13, "Palace Guard smithy"),
    (("southern edge of the royal market",), 39, "southern side of the Royal Market"),
    (("centre of the royal market",), 39, "centre of the Royal Market"),
    # The look lists west, south, north and east. Quow also records southwest.
    (("wooden benches by the walls", "main desk is to the south"), 14, "northeastern part of the main hall"),
    (("area around the main desk",), 14, "southeastern part of the main hall"),
    # Pishe garden looks do not repeat the Quow short, and a one-exit pool
    # can otherwise stay glued to a Salis Street room that also prints southeast.
    (("gates leading into the apothecary gardens sits here",), 1, "Salis Street, at the east gate to Apothecary Gardens"),
    (("golden arch stands over the entrance to the pishe gardens",), 1, "path through Apothecary Gardens", 578, 480),
    (("majestic weeping willow towers overhead",), 10, "entrance to the Pishe Gardens"),
    (("deep pool has been created here by a waterfall cascading over",), 10, "natural pool"),
    (("this is a large hot tub",), 10, "hot tub"),
    (("this hot spring is both wide and",), 10, "hot spring"),
    # This docks-road look does not repeat the Quow short, and a later look
    # can otherwise stay on an underdocks room that also prints east and west.
    (("~~~d+", "dd@d", "running along the edges of the docks"), 1, "road through the docks", 214, 452),
    # The junction names Park Lane and Salis Street after "to the" and "toward".
    # Those phrases are this room, but the neighbour check treats them as exits.
    # A cold locate can otherwise stay on Myrtle Street.
    (("four-way junction of prouts",), 1, "intersection of Prouts, Salis Street and Park Lane", 592, 438),
)

# City and region maps stay outdoors. Every other Quow map is an interior.
OUTDOOR_MAPS = {1, 16, 17, 21, 23, 25, 27, 31, 32, 38, 39, 45, 46, 48, 54, 57, 99}

# Live rooms whose exits Quow omitted. Confirmed from the Barbican vault walk
# and from dbo.location: Nella prints north and up, the iron vault prints south.
LIVE_LINKS = (
    (1, "Nella's vault", 978, 807, "n", "inside the vault"),
    (1, "inside the vault", 978, 807, "s", "Nella's vault"),
)

_rooms: dict[str, dict] = {}
_exits: dict[str, dict[str, str]] = {}
_by_short: dict[tuple[int, str], list[str]] = {}
_loaded = False
_here = {"room_id": "", "block": "", "move": ""}
# A failed placement used to replay the last two million characters on every
# locate. The same room then paid that replay several times per view.
_miss_key = ""
# Placement walks shared room state. Spectator threads must not follow
# two rooms at once, or the marker stays on the last confirmed fix.
_LOCK = threading.RLock()


def load() -> None:
    global _loaded
    if _loaded:
        return
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("SELECT room_id, map_id, xpos, ypos, room_short, room_type FROM rooms")
    for room_id, map_id, xpos, ypos, short, kind in cur.fetchall():
        room = {
            "room_id": room_id,
            "map_id": int(map_id),
            "x": int(xpos),
            "y": int(ypos),
            "name": short or "",
            "kind": kind or "",
        }
        _rooms[room_id] = room
        _by_short.setdefault((int(map_id), (short or "").lower()), []).append(room_id)
    cur.execute("SELECT room_id, connect_id, exit, guessed FROM room_exits")
    pending_exits = []
    for room_id, connect_id, exit_name, guessed in cur.fetchall():
        if room_id in _rooms and connect_id in _rooms and exit_name:
            pending_exits.append((int(guessed or 0), room_id, exit_name.lower(), connect_id))
    # A guessed duplicate must not replace the confirmed exit of the same name.
    for guessed, room_id, exit_name, connect_id in sorted(pending_exits, reverse=True):
        _exits.setdefault(room_id, {})[exit_name] = connect_id
    con.close()
    _apply_live_links()
    _loaded = True


def _room_at(map_id: int, short: str, x: int, y: int) -> str:
    for room_id in _by_short.get((map_id, short.lower()), []):
        room = _rooms[room_id]
        if room["x"] == x and room["y"] == y:
            return room_id
    return ""


def _apply_live_links() -> None:
    for map_id, src_short, x, y, exit_name, dest_short in LIVE_LINKS:
        src = _room_at(map_id, src_short, x, y)
        dest = _room_at(map_id, dest_short, x, y)
        if src and dest:
            _exits.setdefault(src, {})[exit_name] = dest


def image_path(map_id: int) -> Path:
    info = MAPS.get(int(map_id))
    if not info:
        return IMAGE_DIR / "am.png"
    return IMAGE_DIR / info[1]


def map_name(map_id: int) -> str:
    info = MAPS.get(int(map_id))
    return info[0] if info else "Ankh-Morpork"


def place_of(room_id: str) -> dict | None:
    load()
    room = _rooms.get(room_id)
    if not room:
        return None
    return {
        "map": map_name(room["map_id"]),
        "map_id": room["map_id"],
        "x": room["x"],
        "y": room["y"],
        "kind": "circle" if room["kind"] == "outside" else "square",
        "name": room["name"],
        "room_id": room_id,
        "image": str(image_path(room["map_id"])),
    }


def printed_exits(block: str) -> set[str]:
    low = " ".join(block.lower().split())
    at = low.rfind("obvious exit")
    if at < 0:
        return set()
    blob = low[at:]
    stop = blob.find(".")
    if stop >= 0:
        blob = blob[:stop]
    blob = blob.split(">")[0]
    found = set()
    # "journey west" is its own exit. The word west inside it is not a bare west.
    for long_name, short in COMPASS.items():
        if re.search(rf"\bjourney {long_name}\b", blob):
            found.add("journey " + short)
    blob = re.sub(
        r"\bjourney (?:northeast|northwest|southeast|southwest|north|south|east|west)\b",
        " ",
        blob,
    )
    for long_name, short in COMPASS.items():
        if re.search(rf"\b{long_name}\b", blob):
            found.add(short)
    return found


def exits_fit(room_id: str, block: str, strict: bool = True) -> bool:
    """Printed exits must agree with the Quow room.

    Quow sometimes omits a printed exit, such as north from Nella's vault.
    A graph step only needs one printed exit in common. A name match stays strict.
    """
    wanted = printed_exits(block)
    if not wanted:
        return True
    have = set(_exits.get(room_id, {}))
    if not have:
        return not strict
    if strict:
        return wanted <= have
    return bool(wanted & have)


def command_exit(command: str) -> str:
    low = command.strip().lower()
    if low in COMPASS:
        return COMPASS[low]
    return low


def room_step(command: str) -> bool:
    """True when the command can leave the room that was already placed."""
    low = command.strip().lower()
    if command_exit(low) in FROM_COMPASS or low in ("out", "in", "backward"):
        return True
    word = low.split()[0] if low else ""
    return word in ("enter", "leave", "go", "climb")


# Coin names include a city. Ground money is not the city the room is in.
_CITY_COINS = re.compile(
    r"\b(?:ankh-morpork|sto-lat|sto lat)\s+"
    r"(?:ten-dollars?|half-dollars?|dollars?|ten-pence|half-pence|"
    r"half-penn(?:y|ies)|penn(?:y|ies)|pence|royals?)\b"
)
# A watch officer's title names the city without putting the room outdoors.
_CITY_TITLES = re.compile(r"\bankh-morpork city watch\b|\bankh morpork city watch\b")
# NPC speech can name a city in an accent line after the room description.
_CITY_ACCENTS = re.compile(
    r"\b(?:ankh-morpork|ankh morpork|bes pelargic|sto-lat|sto lat|djelibeybi|genua|ephebe|klatch|uberwald)\s+accent\b"
)
# A road outside the walls names the city as a distant landmark, not as this room.
_CITY_DISTANT = re.compile(
    r"\bcity walls of\b.{0,48}?\b(?:ankh-morpork|ankh morpork|bes pelargic|sto-lat|sto lat|djelibeybi|genua)\b"
    r"|\blies the city of\b.{0,48}?\b(?:ankh-morpork|ankh morpork|bes pelargic|sto-lat|sto lat|djelibeybi|genua)\b"
)


def city_text(block: str) -> str:
    """Room text with city-named coins, watch titles, and speech accents removed."""
    low = " ".join(block.lower().split())
    # Chatter after the exits is not the room. "from Genua" named the city
    # and made an Ankh-Morpork street fail city_fits.
    at = low.rfind("obvious exit")
    if at >= 0:
        stop = low.find(".", at)
        if stop >= 0:
            low = low[: stop + 1]
    # Room glyphs sit between words, including between "of" and the city name.
    low = re.sub(r"[^a-z'\s-]+", " ", low)
    low = " ".join(low.split())
    low = _CITY_COINS.sub(" ", low)
    low = _CITY_TITLES.sub(" ", low)
    # "Bes Pelargic accent" names the speaker, not the city the room is in.
    low = _CITY_ACCENTS.sub(" ", low)
    # "city walls of Ankh-Morpork loom" and "lies the city of Ankh-Morpork"
    # describe a road outside the walls.
    return _CITY_DISTANT.sub(" ", low)


# Outdoor Quow maps named by the room text. A city change must not stay on the previous map.
_CITY_MAPS = (
    ("sto-lat", 39),
    ("sto lat", 39),
    ("bes pelargic", 17),
    ("djelibeybi", 23),
    ("ankh-morpork", 1),
    ("ankh morpork", 1),
    ("city of ankh", 1),
    ("genua", 27),
)
_SHORT_SKIP = {
    "side", "edge", "corner", "somewhere", "section", "outside", "inside",
    "near", "just", "from", "with", "the", "and", "for", "room", "street", "road",
    "front", "shop", "shops", "building", "buildings", "house", "houses",
    "gate", "gates", "wall", "walls",
}


def named_city_map(block: str) -> int | None:
    """Outdoor map named by this room, or None when the text names no single city."""
    low = city_text(block)
    found = set()
    for phrase, map_id in _CITY_MAPS:
        if re.search(r"\b" + re.escape(phrase) + r"\b", low):
            found.add(map_id)
    if len(found) == 1:
        return next(iter(found))
    return None


def named_indoor_map(block: str) -> int | None:
    """Indoor map named by this room, or None when the text names no indoor map."""
    low = " ".join(block.lower().split())
    # Outdoor streets name Pseudopolis Yard or the Watch House as a neighbour.
    # Those rooms stay on the Ankh-Morpork map. The interior look names the
    # Watch House as the room itself.
    inside_house = (
        "main hall of the watch house" in low
        or "wooden benches by the walls" in low
        or "prison cell" in low
        or "booking room" in low
        or (
            "watch house" in low
            and "pseudopolis yard" not in low
            and "lower broadway" not in low
            and "seen" not in low
        )
    )
    if inside_house:
        return 14
    # Outdoor garden paths can mention the Pishe Gardens. These phrases are
    # the rooms inside that garden, on AM Temples.
    if (
        "majestic weeping willow towers overhead" in low
        or "deep pool has been created here by a waterfall cascading over" in low
        or "this is a large hot tub" in low
        or "this hot spring is both wide and" in low
    ):
        return 10
    return None


def city_place(block: str, map_id: int) -> str:
    """Place a room on the city named in its text.

    Quow shorts do not always match the printed opening. Sto Lat calls the
    southern market room an edge, while Quow stores it as the southern side.
    """
    found = unique_short(block, map_id)
    if found:
        return found
    want = printed_exits(block)
    if not want:
        return ""
    low = " ".join(block.lower().split())
    hits = []
    for room_id, room in _rooms.items():
        if room["map_id"] != map_id or compass_exits(room_id) != want:
            continue
        words = [
            word
            for word in re.findall(r"[a-z']+", room["name"].lower())
            if len(word) >= 5 and word not in _SHORT_SKIP
        ]
        short = room["name"].lower()
        streets = re.findall(
            r"[a-z']+(?:\s+[a-z']+){0,3}\s+(?:street|way|road|lane|avenue|broadway)",
            short,
        )
        streets += re.findall(r"street of(?:\s+[a-z']+)+", short)
        # A shared adjective such as "small" must not place Fast Lane from a
        # cemetery look. The street named by the Quow short has to be printed.
        if streets and not any(street in low for street in streets):
            continue
        # "Body Street" has no word of 5 letters. The printed street and the
        # exact exits are enough when that pair matches only one room.
        if words and all(word in low for word in words):
            hits.append(room_id)
        elif not words and streets and any(street in low for street in streets):
            hits.append(room_id)
    if len(hits) == 1:
        return hits[0]
    return ""


def city_fits(room_id: str, block: str) -> bool:
    """False when an outdoor room is on a different city from the printed text."""
    named = named_city_map(block)
    room = _rooms.get(room_id)
    if not named or not room:
        return True
    if room["map_id"] not in OUTDOOR_MAPS:
        return True
    return room["map_id"] == named


def _pick(hits: list[str], block: str) -> str:
    """Choose one room from several candidates that share a name."""
    if not hits:
        return ""
    fitted = [room_id for room_id in hits if exits_fit(room_id, block, strict=False)]
    pool = fitted or hits
    if _here["room_id"]:
        here = _rooms.get(_here["room_id"])
        if here:
            linked = []
            exits = _exits.get(_here["room_id"], {})
            for room_id in pool:
                if room_id in exits.values():
                    linked.append(room_id)
                elif (
                    _rooms[room_id]["map_id"] == here["map_id"]
                    and _rooms[room_id]["x"] == here["x"]
                    and _rooms[room_id]["y"] == here["y"]
                ):
                    linked.append(room_id)
            if len(linked) == 1:
                return linked[0]
            same_map = [room_id for room_id in pool if _rooms[room_id]["map_id"] == here["map_id"]]
            if len(same_map) == 1:
                return same_map[0]
    if len(pool) == 1:
        return pool[0]
    return ""


def _neighbour_mention(low: str, phrase: str) -> bool:
    """True when the phrase only names a room reached through an exit."""
    return bool(
        re.search(
            r"\b(toward|towards|to the|leads to|eventually to|door leads to)\b.{0,48}"
            + re.escape(phrase),
            low,
        )
    )


def seed(block: str) -> str:
    low = " ".join(block.lower().split())
    for item in SEEDS:
        phrases, map_id, short = item[0], item[1], item[2]
        if all(phrase in low for phrase in phrases):
            # Caught Red-Handed says the south door leads to Filigree Street
            # between two shops. That names the street outside, not this room.
            if any(_neighbour_mention(low, phrase) for phrase in phrases):
                continue
            hits = list(_by_short.get((map_id, short.lower()), []))
            if len(item) >= 5:
                hits = [
                    room_id
                    for room_id in hits
                    if _rooms[room_id]["x"] == item[3] and _rooms[room_id]["y"] == item[4]
                ]
            picked = _pick(hits, block)
            if picked:
                return picked
    return ""


def generic_short(map_id: int, short: str) -> bool:
    """True when this short is only a street name shared by other rooms."""
    needle = short.lower()
    others = 0
    for (hit_map, other), room_ids in _by_short.items():
        if hit_map != map_id or other == needle or needle not in other:
            continue
        others += len(room_ids)
        if others >= 2:
            return True
    return False


def unique_short(block: str, map_id: int | None = None) -> str:
    """A Quow short that belongs to only one room and appears in this room text."""
    low = " ".join(block.lower().split())
    hits = []
    for (hit_map, short), room_ids in _by_short.items():
        if map_id is not None and hit_map != map_id:
            continue
        indoor_short = map_id is not None and map_id not in OUTDOOR_MAPS and len(short) >= 8
        if len(room_ids) != 1 or (len(short) < 12 and not indoor_short) or short not in low:
            continue
        if indoor_short and not exits_equal(room_ids[0], block):
            continue
        # A street description can name a distant gate. That is not this room.
        if re.search(r"\b(toward|towards|to the|leads to|eventually to)\b.{0,40}" + re.escape(short), low):
            continue
        # A junction names the crossing street. That short is not this room.
        if re.search(r"\b(junction of|corner of)\b.{0,60}" + re.escape(short), low):
            continue
        # "Cabbage Street" is one Quow short, but many rooms use that street name.
        if generic_short(hit_map, short) and not exits_equal(room_ids[0], block):
            continue
        if exits_fit(room_ids[0], block):
            hits.append((len(short), room_ids[0]))
    if not hits:
        return ""
    hits.sort(reverse=True)
    if len(hits) == 1 or hits[0][0] > hits[1][0]:
        return hits[0][1]
    return ""


def compass_exits(room_id: str) -> set[str]:
    return {name for name in _exits.get(room_id, {}) if name in FROM_COMPASS}


def exits_equal(room_id: str, block: str) -> bool:
    wanted = printed_exits(block)
    return bool(wanted) and wanted == compass_exits(room_id)


def exits_agree(room_id: str, block: str) -> bool:
    """True when the only exit mismatch is one exit Quow or the look omitted.

    Quow's southeastern Pseudopolis Yard omits east, and the northern Brass
    Bridge omits down. A plain subset check also lets a two-exit street match
    a plaza that happens to include those exits, and the marker then walks
    the wrong graph.
    """
    wanted = printed_exits(block)
    if not wanted:
        return True
    # An outdoor road can print a journey exit and omit other exits Quow recorded.
    if any(name.startswith("journey ") for name in wanted):
        have = set(_exits.get(room_id, {}))
        return bool(have) and wanted <= have
    have = compass_exits(room_id)
    if not have:
        return exits_fit(room_id, block, strict=False)
    if wanted == have:
        return True
    return len(wanted ^ have) == 1 and (wanted <= have or have <= wanted)


def local_streets(block: str) -> set[str]:
    """Street names that describe this room, not a distant junction."""
    text = " ".join(block.split())
    at = text.lower().rfind("obvious exit")
    prose = text[:at] if at >= 0 else text
    prose = re.sub(r"\b[Ii]n the distance\b.{0,90}", " ", prose)
    # A street named only as visible from here is not this room's street.
    # The Tump gravel path says a part of Endless Street can be seen.
    prose = re.sub(
        r"\b(?:a part of |part of )?[A-Za-z][A-Za-z' -]{0,40}\s+(?:Street|Way|Road|Lane|Avenue|Broadway)\s+can be seen\b.{0,40}",
        " ",
        prose,
        flags=re.I,
    )
    prose = re.sub(
        r"\b(?:[Tt]oward|[Tt]owards|[Ll]eads to|[Ll]ead to|[Ll]eading to|[Ll]eading through to|[Ll]eads through to|[Ee]ventually to)\b.{0,50}",
        " ",
        prose,
    )
    # A neighbouring road named as leading away is not this room's street.
    # Five Ways says Quarry Lane leads into troll country, and that mention
    # must not reject the junction whose short has no street name.
    prose = re.sub(
        r"\b[A-Z][A-Za-z'-]+(?:\s+[A-Z][A-Za-z'-]+){0,3}\s+(?:Street|Way|Road|Lane|Avenue|Broadway)\s+(?:leads into|lead into|leads to|lead to|runs to|run to)\b.{0,60}",
        " ",
        prose,
    )
    # Map glyphs sit between words. Drop them so Tenth Egg Street stays one name.
    prose = re.sub(r"[^A-Za-z'\s]+", " ", prose)
    found = set()
    for match in re.finditer(
        r"\b([A-Z][A-Za-z'-]+(?:\s+[A-Z][A-Za-z'-]+){0,3})\s+(Street|Way|Road|Lane|Avenue|Broadway)\b",
        prose,
    ):
        lead = match.group(1).split()[0].lower()
        if lead in {"the", "a", "an", "this", "that"}:
            continue
        found.add(match.group(0).lower())
    for match in re.finditer(r"\bStreet of(?:\s+[A-Z][A-Za-z'-]+)+\b", prose):
        found.add(match.group(0).lower())
    return found


def street_fits(room_id: str, block: str) -> bool:
    """False when the look names a street that this Quow room does not."""
    streets = local_streets(block)
    if not streets:
        return True
    room = _rooms.get(room_id)
    if not room:
        return False
    short = room["name"].lower()
    if any(street in short for street in streets):
        return True
    # A gate or shop short may omit the street. Accept it only when the
    # printed exits match exactly, so a one-exit shop cannot sit on the street.
    if not local_streets(short + "."):
        return exits_equal(room_id, block)
    return False


def _stays_here(room_id: str, block: str) -> bool:
    """A look or list reprints the room. A backward-only shop has no compass exits."""
    room = _rooms.get(room_id)
    if room and room["map_id"] not in OUTDOOR_MAPS:
        import hunt_loop

        if hunt_loop.outdoors(block):
            return False
    # Matching exits alone is not enough. The underdocks and the docks road
    # can both print east and west, and the printed room has changed.
    if exits_equal(room_id, block) and same_printed_room(block, _here.get("block") or ""):
        return True
    if printed_exits(block):
        return False
    low = " ".join(block.lower().split())
    if "obvious exit: backward" not in low and "obvious exits: backward" not in low:
        return False
    exits = _exits.get(room_id, {})
    return len(exits) == 1


def neighbour_fit(room_id: str, block: str) -> str:
    """Pick the unique neighbouring room whose exits match this arrival.

    Alias walks print each room without a direction echo, so the next room
    has to be inferred from the Quow graph.
    """
    # A look that still fits this room is not an arrival next door. One
    # omitted exit must not slide the marker onto a neighbour.
    if printed_exits(block) and exits_agree(room_id, block) and street_fits(room_id, block):
        return ""
    dests = []
    seen = {room_id}
    for dest in _exits.get(room_id, {}).values():
        if dest not in seen:
            dests.append(dest)
            seen.add(dest)
    here = _rooms.get(room_id)
    if here:
        for other_id, room in _rooms.items():
            if other_id in seen:
                continue
            if (
                room["map_id"] == here["map_id"]
                and room["x"] == here["x"]
                and room["y"] == here["y"]
            ):
                dests.append(other_id)
                seen.add(other_id)
    exact = [dest for dest in dests if exits_equal(dest, block)]
    if len(exact) == 1:
        return exact[0]
    named = seed(block)
    if named and named in exact:
        return named
    # A backward-only shop prints no compass exit. exits_fit then accepts every
    # neighbour, so that empty match must not choose the street outside.
    if not printed_exits(block):
        return ""
    strict = [dest for dest in dests if exits_fit(dest, block, strict=True) and street_fits(dest, block)]
    if len(strict) == 1:
        return strict[0]
    # Quow sometimes omits a printed exit. Accept the unique neighbour whose
    # recorded exits are all printed here, or whose exits contain every print.
    agreed = [dest for dest in dests if exits_agree(dest, block) and street_fits(dest, block)]
    if len(agreed) == 1:
        return agreed[0]
    return ""


def recent_room_moves(text: str, limit: int = 3) -> list[str]:
    """Last few room-changing commands, oldest first."""
    import hunt_loop

    plain = hunt_loop.plain(text[-250000:] if len(text) > 250000 else text)
    aliases: dict[str, list[str]] = {}
    found = []
    echoes = list(re.finditer(r">> (?:'([^']*)'|\"([^\"]*)\")", plain))
    for index, match in enumerate(echoes):
        cmd = (match.group(1) or match.group(2) or "").strip().lower()
        defined = re.match(r"alias\s+(\S+)\s+(.+)$", cmd, re.I)
        if defined:
            steps = []
            usable = True
            for step in defined.group(2).split(";"):
                step = step.strip().lower()
                if not step:
                    continue
                if not room_step(step) or "$" in step:
                    usable = False
                    break
                steps.append(step if command_exit(step) in FROM_COMPASS or step in ("out", "in", "backward") else step.split()[0])
            if usable and steps:
                aliases[defined.group(1).lower()] = steps
            else:
                aliases.pop(defined.group(1).lower(), None)
            continue
        if cmd in aliases:
            end = echoes[index + 1].start() if index + 1 < len(echoes) else len(plain)
            rooms = 0
            pos = match.end()
            low = plain.lower()
            while True:
                at = low.find("obvious exit", pos)
                if at < 0 or at >= end:
                    break
                stop = plain.find(".", at)
                if stop < 0 or stop >= end:
                    break
                rooms += 1
                pos = stop + 1
            found.extend(aliases[cmd][:rooms])
            continue
        word = cmd.split()[0] if cmd else ""
        if room_step(cmd):
            found.append(cmd if command_exit(cmd) in FROM_COMPASS or cmd in ("out", "in", "backward") else word)
    return found[-limit:]


def follow_trail(room_id: str, steps: list[str], block: str) -> str:
    """Walk earlier missed steps on the graph, then fit the printed room."""
    cursor = room_id
    for step in steps[:-1]:
        exit_name = command_exit(step)
        exits = _exits.get(cursor, {})
        nxt = exits.get(exit_name)
        if not nxt and exit_name in ("backward", "out", "in") and len(exits) == 1:
            nxt = next(iter(exits.values()))
        if not nxt:
            return ""
        cursor = nxt
    if not steps:
        return ""
    return follow(cursor, steps[-1], block)


def follow(room_id: str, command: str, block: str) -> str:
    exit_name = command_exit(command)
    exits = _exits.get(room_id, {})
    nxt = exits.get(exit_name)
    # Shops print backward or out. Quow stores that link as the one compass exit.
    if not nxt and exit_name in ("backward", "out", "in") and len(exits) == 1:
        nxt = next(iter(exits.values()))
    if nxt and follow_fits(nxt, block):
        return nxt
    other = stacked(room_id, block)
    if other and follow_fits(other, block):
        return other
    return ""


def underdock_room(block: str) -> bool:
    """True inside the Ankh underdocks. The docks road only mentions the stairs."""
    low = " ".join((block or "").lower().split())
    return (
        "underneath this jetty" in low
        or "underneath the jetty is known as the underdocks" in low
        or "damp gloom of the underdocks" in low
        or "worn wooden ladder leads out of the gloom" in low
    )


def map_fits(room_id: str, block: str) -> bool:
    """Underdock looks belong on AM Docks. The docks road does not."""
    room = _rooms.get(room_id)
    if not room:
        return False
    under = underdock_room(block)
    if int(room["map_id"]) == 5:
        return under
    return not under


def follow_fits(room_id: str, block: str) -> bool:
    """True when the room reached by a walked exit matches this look."""
    if not map_fits(room_id, block):
        return False
    if exits_agree(room_id, block) and street_fits(room_id, block):
        return True
    room = _rooms.get(room_id) or {}
    # A bridge look can name the street it carries. Quow's short may omit
    # that street, and the look can print one exit Quow left out.
    if exits_agree(room_id, block) and not local_streets((room.get("name") or "") + "."):
        return True
    # Indoor looks print out, left, and right. Those are not compass exits,
    # so the printed compass set is only the part that still matches.
    if room.get("map_id") not in OUTDOOR_MAPS or room.get("kind") == "inside":
        wanted = printed_exits(block)
        have = compass_exits(room_id)
        if wanted and have and wanted <= have:
            return True
    # A walked arrival can land where Quow recorded exits the live room
    # does not print, such as Endless Street in the Tump. The graph edge
    # already chose this room. Keep it when the street fits and every
    # printed exit is one Quow recorded.
    if street_fits(room_id, block):
        wanted = printed_exits(block)
        have = compass_exits(room_id)
        if wanted and have and wanted <= have:
            return True
    return False


def stacked(room_id: str, block: str) -> str:
    """A missing Quow exit can still lead to another room on the same pixel."""
    here = _rooms.get(room_id)
    if not here:
        return ""
    hits = []
    for other_id, room in _rooms.items():
        if other_id == room_id:
            continue
        if room["map_id"] != here["map_id"] or room["x"] != here["x"] or room["y"] != here["y"]:
            continue
        if (exits_agree(other_id, block) and street_fits(other_id, block)) or not _exits.get(other_id):
            hits.append(other_id)
    named = seed(block)
    if named and named in hits:
        return named
    if len(hits) == 1:
        return hits[0]
    return ""


_MAP_GLYPHS = set("*$@&+#%|^-=/\\xX")


def _room_prose(block: str) -> str:
    """Drop command results printed before the room's own minimap."""
    lines = block.splitlines()
    start = 0
    for index, line in enumerate(lines):
        stripped = line.lstrip()
        # A look often reprints the first map line on the prompt line.
        if stripped.startswith(">"):
            stripped = stripped[1:].lstrip()
        if not stripped:
            continue
        cut = 0
        while cut < len(stripped) and (stripped[cut] in _MAP_GLYPHS or stripped[cut] == " "):
            cut += 1
        prefix = stripped[:cut]
        # A glyph-only top row is still the start of the room. Waiting for a
        # letter on that row drops the first description line of the next row.
        if cut and any(ch in _MAP_GLYPHS for ch in prefix):
            start = index
            break
    return "\n".join(lines[start:])


def room_key(block: str) -> str:
    """Stable text for one printed room, through its exits sentence."""
    low = " ".join(_room_prose(block).lower().split())
    low = re.sub(r"^>>\s+(?:'[^']*'|\"[^\"]*\")\s*", "", low)
    at = low.rfind("obvious exit")
    if at < 0:
        return ""
    stop = low.find(".", at)
    if stop < 0:
        return ""
    prose = low[: stop + 1]
    # Minimap glyphs are not letters. The description starts at the first word.
    match = re.search(r"[a-z].*", prose)
    return match.group(0) if match else prose


def place_key(block: str) -> str:
    """Room identity that ignores weather, glyphs, and passing chatter."""
    key = room_key(block)
    key = re.sub(r"\b(?:one or two people|a number of people)\b[^.]*\.", " ", key)
    weather = re.search(r"\bit is an? ", key)
    if weather and weather.start() > 40:
        key = key[: weather.start()]
    key = re.sub(r"[^a-z' ]+", " ", key)
    key = re.sub(r"\s+", " ", key).strip()
    return key


_WALK = {
    "north",
    "south",
    "east",
    "west",
    "northeast",
    "northwest",
    "southeast",
    "southwest",
    "up",
    "down",
    "out",
    "in",
    "backward",
}


def block_walk(block: str) -> str:
    """Compass step that printed this room, or empty after a look or other command."""
    match = re.match(r">> (?:'([^']*)'|\"([^\"]*)\")", (block or "").lstrip())
    if not match:
        return ""
    cmd = (match.group(1) or match.group(2) or "").strip().lower()
    word = cmd.split()[0] if cmd else ""
    if cmd in _WALK:
        return cmd
    if word in _WALK:
        return word
    return ""


def same_printed_room(block: str, other: str) -> bool:
    key = place_key(block)
    seen = place_key(other)
    if not key or not seen:
        return False
    if key == seen:
        return True
    # A look can keep the same room and only change a passing sentence.
    shorter, longer = (key, seen) if len(key) <= len(seen) else (seen, key)
    return len(shorter) >= 48 and shorter in longer


def locate(text: str, block: str, last_command) -> dict | None:
    """Return the Quow placement for this room block, or None."""
    with _LOCK:
        return _locate(text, block, last_command)


def _locate(text: str, block: str, last_command) -> dict | None:
    global _miss_key
    load()
    if not block:
        return None
    named = named_city_map(block) or named_indoor_map(block)
    if block == _here["block"] and _here["room_id"] and city_fits(_here["room_id"], block) and map_fits(_here["room_id"], block):
        return place_of(_here["room_id"])
    # Chatter after the exits lengthens the same room block. That is not a new arrival.
    if (
        _here["room_id"]
        and _here["block"]
        and block.startswith(_here["block"])
        and city_fits(_here["room_id"], block)
        and map_fits(_here["room_id"], block)
    ):
        _here["block"] = block
        return place_of(_here["room_id"])
    command = last_command(text)
    here = _rooms.get(_here["room_id"])
    room_id = ""
    walked = block_walk(block)
    # A look reprints the room already reached. Following the earlier move
    # again would walk the marker off that room. A walked step must still
    # move, because repeated docks rooms print the same sentence and exits.
    if (
        _here["room_id"]
        and command
        and not walked
        and same_printed_room(block, _here["block"])
        and exits_agree(_here["room_id"], block)
    ):
        return place_of(_here["room_id"])
    # A keypad step has to move the marker. Follow that exit before a seed,
    # because a shop description can name the street outside.
    if _here["room_id"] and command:
        room_id = follow(_here["room_id"], command, block)
        # The look can repeat the room already reached. A failed follow of
        # that earlier move must not throw the placement into a full replay.
        if (
            not room_id
            and not walked
            and exits_agree(_here["room_id"], block)
            and street_fits(_here["room_id"], block)
            and same_printed_room(block, _here["block"])
        ):
            return place_of(_here["room_id"])
        # A slow view can miss a room. Walk the last steps from the placed room
        # only when this look no longer fits where the marker is standing.
        if (
            not room_id
            and not (
                exits_agree(_here["room_id"], block)
                and street_fits(_here["room_id"], block)
                and same_printed_room(block, _here["block"])
            )
        ):
            steps = recent_room_moves(text)
            if steps and steps[-1] == command:
                for width in (2, 3):
                    if len(steps) >= width:
                        room_id = follow_trail(_here["room_id"], steps[-width:], block)
                        if room_id:
                            break
    if room_id and not city_fits(room_id, block):
        room_id = ""
    # A loose follow can keep the marker on the wrong street. Drop it when
    # each side has an exit the other does not. An exit Quow omitted still
    # belongs to the room the walked direction reached.
    if room_id and printed_exits(block) and not exits_agree(room_id, block) and not (command and follow_fits(room_id, block)):
        room_id = ""
    if room_id and not street_fits(room_id, block) and not (command and follow_fits(room_id, block)):
        room_id = ""
    if not room_id:
        room_id = seed(block)
    if room_id and not city_fits(room_id, block):
        room_id = ""
    if room_id and not street_fits(room_id, block) and not (command and follow_fits(room_id, block)):
        room_id = ""
    # A walked step must not stay on the previous room. Repeated street
    # rooms can print the same sentence and the same exits.
    if (
        not room_id
        and not command
        and _here["room_id"]
        and exits_equal(_here["room_id"], block)
        and city_fits(_here["room_id"], block)
        and same_printed_room(block, _here["block"])
    ):
        room_id = _here["room_id"]
    if not room_id and _here["room_id"] and not command and _stays_here(_here["room_id"], block) and city_fits(_here["room_id"], block):
        room_id = _here["room_id"]
    if not room_id and _here["room_id"] and not command:
        room_id = neighbour_fit(_here["room_id"], block)
        if room_id and not city_fits(room_id, block):
            room_id = ""
    if not room_id:
        room_id = unique_short(block, named if named else (here["map_id"] if here else None))
    if room_id and not street_fits(room_id, block) and not (command and follow_fits(room_id, block)):
        room_id = ""
    if not room_id and named:
        room_id = city_place(block, named)
    if not room_id and here and here["map_id"] in OUTDOOR_MAPS:
        # Street looks often omit the city name. The current map still places
        # a junction whose short and exits are unique.
        room_id = city_place(block, here["map_id"])
    if room_id and not street_fits(room_id, block) and not (command and follow_fits(room_id, block)):
        room_id = ""
    if room_id and not map_fits(room_id, block):
        room_id = ""
    if not room_id and here and here["map_id"] not in OUTDOOR_MAPS:
        # Leaving an indoor map: the previous map_id would hide the city room.
        room_id = unique_short(block)
        if room_id and not map_fits(room_id, block):
            room_id = ""
    # The docks road prints the same east and west exits as the rooms under it.
    # Once that false follow is rejected, place the street on Ankh-Morpork.
    if not room_id and here and int(here["map_id"]) == 5 and not underdock_room(block):
        room_id = city_place(block, 1) or unique_short(block, 1)
        if room_id and not map_fits(room_id, block):
            room_id = ""
    if not room_id:
        miss = place_key(block) + "\n" + ",".join(sorted(printed_exits(block))) + "\n" + (command or "")
        if miss and miss == _miss_key:
            return None
        replay(text, last_command)
        if named:
            room_id = city_place(block, named) or seed(block)
            if room_id and city_fits(room_id, block) and (street_fits(room_id, block) or (command and follow_fits(room_id, block))):
                _here["room_id"] = room_id
                _here["block"] = block
                if command:
                    _here["move"] = command
                return place_of(room_id)
        if _here["room_id"] and city_fits(_here["room_id"], block) and street_fits(_here["room_id"], block) and (
            seed(block) == _here["room_id"]
            or (
                not command
                and exits_equal(_here["room_id"], block)
                and same_printed_room(block, _here["block"])
            )
            or (not command and _stays_here(_here["room_id"], block))
            or (
                not command
                and same_printed_room(block, _here["block"])
                and exits_agree(_here["room_id"], block)
            )
        ):
            _here["block"] = block
            _miss_key = ""
            return place_of(_here["room_id"])
        # Replay already walked the alias onto this room. Return that fix
        # even when the look omitted an exit Quow recorded.
        if (
            _here["room_id"]
            and city_fits(_here["room_id"], block)
            and street_fits(_here["room_id"], block)
            and same_printed_room(block, _here["block"])
            and (exits_agree(_here["room_id"], block) or follow_fits(_here["room_id"], block))
            and map_fits(_here["room_id"], block)
        ):
            _here["block"] = block
            _miss_key = ""
            return place_of(_here["room_id"])
        _miss_key = miss
        return None
    _miss_key = ""
    _here["room_id"] = room_id
    _here["block"] = block
    if command:
        _here["move"] = command
    return place_of(room_id)


def replay(text: str, last_command) -> None:
    """Walk recent arrivals and keep the last confirmed Quow room."""
    load()
    plain_tail = text[-2000000:] if len(text) > 2000000 else text
    # hunt_loop is imported lazily so this module can load the database alone.
    import hunt_loop

    plain = hunt_loop.plain(plain_tail)
    parts = re.split(r"(?=>> ')", plain)
    pending = ""
    aliases = {}
    alias_steps = []
    for part in parts:
        match = re.match(r">> '([^']+)'", part)
        if match:
            pending = match.group(1).strip()
            alias_steps = []
            defined = re.match(r"alias\s+(\S+)\s+(.+)$", pending, re.I)
            if defined:
                aliases[defined.group(1).lower()] = [
                    step.strip()
                    for step in defined.group(2).split(";")
                    if step.strip() and "$" not in step
                ]
            elif pending.lower() in aliases:
                alias_steps = list(aliases[pending.lower()])
        if "obvious exit" not in part.lower():
            continue
        stepped = room_step(pending)
        for room_part in _room_slices(part):
            room_id = ""
            named = named_city_map(room_part) or named_indoor_map(room_part)
            step = pending
            if alias_steps:
                step = alias_steps.pop(0)
                stepped = room_step(step)
            if _here["room_id"] and stepped:
                room_id = follow(_here["room_id"], step, room_part)
            if room_id and not city_fits(room_id, room_part):
                room_id = ""
            if room_id and stepped and printed_exits(room_part) and not follow_fits(room_id, room_part):
                room_id = ""
            if room_id and not street_fits(room_id, room_part):
                room_id = ""
            if room_id and not map_fits(room_id, room_part):
                room_id = ""
            if not room_id:
                room_id = seed(room_part)
            if room_id and not city_fits(room_id, room_part):
                room_id = ""
            if room_id and not street_fits(room_id, room_part):
                room_id = ""
            if (
                not room_id
                and not stepped
                and _here["room_id"]
                and exits_equal(_here["room_id"], room_part)
                and city_fits(_here["room_id"], room_part)
                and same_printed_room(room_part, _here["block"])
            ):
                room_id = _here["room_id"]
            if not room_id and _here["room_id"] and not stepped and _stays_here(_here["room_id"], room_part) and city_fits(_here["room_id"], room_part):
                room_id = _here["room_id"]
            if not room_id and _here["room_id"] and not stepped:
                room_id = neighbour_fit(_here["room_id"], room_part)
                if room_id and not city_fits(room_id, room_part):
                    room_id = ""
            if not room_id:
                here = _rooms.get(_here["room_id"])
                room_id = unique_short(room_part, named if named else (here["map_id"] if here else None))
            if room_id and not street_fits(room_id, room_part):
                room_id = ""
            if not room_id and named:
                room_id = city_place(room_part, named)
            if not room_id:
                here = _rooms.get(_here["room_id"])
                if here and here["map_id"] in OUTDOOR_MAPS:
                    room_id = city_place(room_part, here["map_id"])
            if room_id and not street_fits(room_id, room_part):
                room_id = ""
            if not room_id:
                here = _rooms.get(_here["room_id"])
                if here and here["map_id"] not in OUTDOOR_MAPS:
                    room_id = unique_short(room_part)
                    if room_id and not map_fits(room_id, room_part):
                        room_id = ""
            if not room_id:
                here = _rooms.get(_here["room_id"])
                if here and int(here["map_id"]) == 5 and not underdock_room(room_part):
                    room_id = city_place(room_part, 1) or unique_short(room_part, 1)
                    if room_id and not map_fits(room_id, room_part):
                        room_id = ""
            if not room_id and _here["room_id"] and not stepped and city_fits(_here["room_id"], room_part):
                # A look repeats the room already reached only when the printed
                # room is the same. One shared exit is not enough: Pishe's pool
                # prints southeast, and so does short way up Salis Street.
                if map_fits(_here["room_id"], room_part) and (
                    _stays_here(_here["room_id"], room_part) or (
                        same_printed_room(room_part, _here["block"])
                        and exits_agree(_here["room_id"], room_part)
                    )
                ):
                    room_id = _here["room_id"]
            if room_id and not map_fits(room_id, room_part):
                room_id = ""
            if room_id:
                _here["room_id"] = room_id
                _here["block"] = room_part
                if pending:
                    _here["move"] = pending
            stepped = False
        pending = ""


def _room_slices(part: str) -> list[str]:
    """Split one console chunk into successive rooms that printed exits."""
    low = part.lower()
    slices = []
    pos = 0
    start = 0
    while True:
        at = low.find("obvious exit", pos)
        if at < 0:
            break
        stop = part.find(".", at)
        if stop < 0:
            break
        slices.append(part[start : stop + 1])
        start = stop + 1
        pos = stop + 1
    return slices or [part]


REVERSE_EXIT = {
    "n": "s",
    "s": "n",
    "e": "w",
    "w": "e",
    "ne": "sw",
    "sw": "ne",
    "nw": "se",
    "se": "nw",
    "u": "d",
    "d": "u",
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


def city_anchor(room_id: str) -> dict | None:
    """Outdoor city room reached from this indoor room, or None."""
    load()
    room = _rooms.get(room_id or "")
    if not room or room["map_id"] in OUTDOOR_MAPS:
        return None
    from collections import deque

    queue = deque([room_id])
    seen = {room_id}
    while queue:
        current = queue.popleft()
        for nxt in _exits.get(current, {}).values():
            if not nxt or nxt in seen or nxt not in _rooms:
                continue
            seen.add(nxt)
            other = _rooms[nxt]
            if other["map_id"] in OUTDOOR_MAPS:
                return place_of(nxt)
            queue.append(nxt)
    return None


def rooms_on_map(map_id: int) -> list[dict]:
    """Rooms drawn on one Quow map, with pixel coordinates."""
    load()
    found = []
    for room_id, room in _rooms.items():
        if room["map_id"] != int(map_id):
            continue
        found.append(
            {
                "room_id": room_id,
                "name": room["name"],
                "x": room["x"],
                "y": room["y"],
            }
        )
    return found


def nearest_room(map_id: int, x: int, y: int, prefer_id: str = "") -> dict | None:
    """Nearest room on this map. A shared pixel keeps the preferred room when it is tied."""
    load()
    best = None
    best_d = None
    tied = []
    for room in rooms_on_map(map_id):
        dist = (room["x"] - int(x)) ** 2 + (room["y"] - int(y)) ** 2
        if best_d is None or dist < best_d:
            best_d = dist
            best = room
            tied = [room]
        elif dist == best_d:
            tied.append(room)
    if prefer_id:
        for room in tied:
            if room["room_id"] == prefer_id:
                return room
    return best


def exit_command(exit_name: str) -> str:
    """Turn a stored Quow exit into the command a walker sends."""
    name = (exit_name or "").lower()
    return FROM_COMPASS.get(name, name)


def _walk_path(start_id: str, dest_id: str, map_id: int | None) -> list[str] | None:
    """Shortest exit walk, optionally limited to one map."""
    from collections import deque

    queue = deque([(start_id, [])])
    seen = {start_id}
    while queue:
        room_id, path = queue.popleft()
        for exit_name, nxt in _exits.get(room_id, {}).items():
            if nxt in seen or nxt not in _rooms:
                continue
            if map_id is not None and _rooms[nxt]["map_id"] != map_id:
                continue
            seen.add(nxt)
            step = path + [exit_command(exit_name)]
            if nxt == dest_id:
                return step
            queue.append((nxt, step))
    return None


def shortest_path(start_id: str, dest_id: str) -> list[str] | None:
    """Shortest exit walk from start to dest, or None when the graph has no path."""
    load()
    if not start_id or not dest_id or start_id not in _rooms or dest_id not in _rooms:
        return None
    if start_id == dest_id:
        return []
    start = _rooms[start_id]
    dest = _rooms[dest_id]
    # Two rooms on one city map can be joined by a shorter walk that leaves
    # through a gate. A city hunt must stay on that map when a city path exists.
    if start["map_id"] == dest["map_id"]:
        same = _walk_path(start_id, dest_id, int(start["map_id"]))
        if same is not None:
            return same
    return _walk_path(start_id, dest_id, None)


def reverse_exit(direction: str) -> str:
    return REVERSE_EXIT.get((direction or "").lower(), "")


def room_after_reverse(room_id: str, direction: str) -> str:
    """Room reached by reversing one saved step from room_id."""
    load()
    back = reverse_exit(direction)
    if not room_id or not back:
        return ""
    exits = _exits.get(room_id, {})
    short = COMPASS.get(back, back)
    return exits.get(short) or exits.get(back) or ""


def rooms_named_in(text: str, map_id: int | None = None) -> list[str]:
    """Room ids whose short name appears in text. Longer names win."""
    load()
    low = " ".join((text or "").lower().split())
    if not low:
        return []
    hits = []
    for room_id, room in _rooms.items():
        if map_id is not None and room["map_id"] != int(map_id):
            continue
        name = (room["name"] or "").strip().lower()
        if len(name) < 8 or name not in low:
            continue
        hits.append((len(name), room_id))
    if not hits:
        return []
    best = max(length for length, _room_id in hits)
    return [room_id for length, room_id in hits if length == best]


def counts() -> dict[str, int]:
    load()
    return {"rooms": len(_rooms), "exits": sum(len(item) for item in _exits.values()), "maps": len(MAPS)}
