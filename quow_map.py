"""Place a Discworld room by walking Quow's exit graph.

The Mudlet package discworldquowmaps ships Quow's database. Room xpos and
ypos are pixel positions on the matching map image. Once a room is known,
a successful move follows that exit. The printed look confirms the arrival.
It does not choose a different room somewhere else on the map. This module
sends no Discworld commands.
"""
from __future__ import annotations

import re
import sqlite3
import threading
import time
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
    # The southeast Goose Gate look names the market, not Quow's corner short.
    (("weather-beaten old market stall", "goose gate"), 1, "southeast corner of the Goose Gate", 536, 1012),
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
    # The shop look does not repeat the Quow short "swish store".
    # A map glyph splits "above mere trade", so the seed uses the shop phrase.
    (("swish little shop",), 1, "swish store"),
    # The couture look says "elegant" and never names Collette. That adjective
    # otherwise places the shop on the Genua elegant veil store.
    (("tasteful and elegant, this shop",), 1, "Collette's Couture"),
    (("collette jupon",), 1, "Collette's Couture"),
    # The summer barbarian camp look names the campsite and the cave mouth,
    # not the Quow short "Outside a cave". A portal arrival otherwise stays
    # on the Ankh-Morpork room the character left.
    (("campsite of the barbarians", "mouth of a large cave"), 38, "Outside a cave", 2125, 103),
    # Least Gate names Pallant Street as the southwest neighbour. That street
    # room also prints northeast and southwest, so the neighbour name otherwise
    # places the carriage stop on Pallant Street.
    (("here stands the least gate of ankh-morpork",), 1, "Least Gate", 1264, 312),
    # Jonas's office look never repeats the Quow short "opulent office".
    # A cold speedwalk otherwise has no start room and faults with no path.
    (("owner of this office must have plenty of money", "leads out to the ridings"), 1, "opulent office", 840, 204),
    # This King's Way look names Seven Sleepers and Speedwell Street. Other
    # King's Way junctions share the same four exits, so the street pair
    # has to pick the intersection.
    (("king's way leads north and south from here", "speedwell street westwards"), 1, "intersection with King's Way, Seven Sleepers and Speedwell Street", 718, 326),
    # The changer look never repeats the Quow short "currency exchange office",
    # and it names no city. A hunt from that room otherwise has no start.
    (("one may buy and sell currency from", "large round table is standing by the windows"), 1, "currency exchange office", 785, 984),
    # The look says "southwestern end of Wood Bridge". Quow stores "southwest
    # end of Wood Bridge". The same look names a junction with Washer Way, and
    # that street room also prints northeast and west.
    (("southwestern end of wood bridge",), 1, "southwest end of Wood Bridge", 1152, 620),
    # The look says "southeasternmost part of Unreal Estate". Quow stores
    # "southeast corner of Unreal Estate", so a cold look otherwise has no room.
    (("southeasternmost part of unreal estate",), 1, "southeast corner of Unreal Estate", 1138, 620),
    # These Green Lumpy Bit looks name the corner. Quow stores most of those
    # rooms as "Green Lumpy Bit", and several rooms share the same exits, so a
    # lost marker otherwise cannot cold-place and the map stops following.
    (("northwest corner of the green lumpy bit",), 1, "Green Lumpy Bit", 1180, 592),
    (("northeast corner of the green lumpy bit",), 1, "Green Lumpy Bit", 1236, 592),
    (("southeastern corner of the green lumpy bit",), 1, "Green Lumpy Bit", 1236, 634),
    (("philosophical-looking building",), 1, "Green Lumpy Bit, outside a philosophical-looking building", 1222, 592),
    # The chapel look never repeats the Quow short. Another Short Street room
    # also prints north, south and west, so a lost marker otherwise stays on
    # the gloomy house two rooms north, whose exits are only north and south.
    (("large chapel with a bell tower sits on the west side of short street",), 1, "Short Street outside a chapel", 718, 1180),
    # The junction look names Ettercap and Merchants, not the Quow short.
    (("busy junction on the southern part of short street", "ettercap street leading off west"), 1, "junction of Short Street with Ettercap and Merchants Streets", 718, 1110),
)

# City and region maps stay outdoors. Every other Quow map is an interior.
OUTDOOR_MAPS = {1, 16, 17, 21, 23, 25, 27, 31, 32, 38, 39, 45, 46, 48, 54, 57, 99}

# Live rooms whose exits Quow omitted. Confirmed from vault walks and dbo.location.
LIVE_LINKS = (
    (1, "Nella's vault", 978, 807, "n", "inside the vault"),
    (1, "inside the vault", 978, 807, "s", "Nella's vault"),
    (27, "safety deposit waiting room", 470, 231, "n", "vault"),
    (27, "vault", 470, 231, "s", "safety deposit waiting room"),
    (25, "cool, dry basement", 124, 391, "e", "octiron-lined strongroom"),
    (25, "octiron-lined strongroom", 124, 391, "w", "cool, dry basement"),
)

_rooms: dict[str, dict] = {}
_exits: dict[str, dict[str, str]] = {}
_by_short: dict[tuple[int, str], list[str]] = {}
_loaded = False
_here = {"room_id": "", "block": "", "move": "", "stamp": "", "placed_stamp": ""}
# A failed placement used to replay the last two million characters on every
# locate. The same room then paid that replay several times per view.
_miss_key = ""
_replay_at = 0.0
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
    _drop_counter_exits()
    _link_brass_bridge_stairs()
    _loaded = True


def _link_brass_bridge_stairs() -> None:
    """Quow omitted down from the northern Brass Bridge to the room below it."""
    north = "3a671f715f4875775d877d13a523eb0bb0f8c606"
    under = "f9c179f02c1f36e4243961e370204f63da28e90f"
    if north in _rooms and under in _rooms:
        _exits.setdefault(north, {})["d"] = under


def _drop_counter_exits() -> None:
    """Drop shop exits into behind-the-counter rooms. Those are not player exits.

    Tarnach's Ankh-Morpork shop prints only southwest. Quow also records east
    into the counter room, and a walker that trusts that exit faults.
    """
    drop = []
    for room_id, exits in _exits.items():
        source = str((_rooms.get(room_id) or {}).get("name") or "").lower()
        if "behind the counter" in source:
            continue
        for exit_name, dest in exits.items():
            dest_name = str((_rooms.get(dest) or {}).get("name") or "").lower()
            if "behind the counter" in dest_name:
                drop.append((room_id, exit_name))
    for room_id, exit_name in drop:
        _exits.get(room_id, {}).pop(exit_name, None)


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


def room_on_pixel(map_id: int, x: int, y: int, block: str) -> str:
    """Room on this map pixel whose exits agree with the look."""
    load()
    hits = [
        room_id
        for room_id, room in _rooms.items()
        if int(room["map_id"]) == int(map_id) and int(room["x"]) == int(x) and int(room["y"]) == int(y)
    ]
    agreed = [room_id for room_id in hits if exits_agree(room_id, block) and map_fits(room_id, block)]
    if len(agreed) == 1:
        return agreed[0]
    if len(hits) == 1:
        return hits[0]
    return ""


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
    # "swim south" is not a walk exit. Quow underdock rooms record only the
    # walk exits, so the swim word must not count as south or west.
    blob = re.sub(
        r"\bswim (?:northeast|northwest|southeast|southwest|north|south|east|west)\b",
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


def look_through(command: str) -> bool:
    """True when the command printed a neighbouring room, not the room we are in."""
    parts = command.strip().lower().split()
    if len(parts) != 2 or parts[0] not in ("look", "l", "glance"):
        return False
    shorts = {"n", "s", "e", "w", "ne", "nw", "se", "sw", "u", "d"}
    return parts[1] in COMPASS or parts[1] in shorts or parts[1] in (
        "out",
        "in",
        "up",
        "down",
        "backward",
        "left",
        "right",
    )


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


def city_hits(block: str, map_id: int) -> list[str]:
    """Rooms on this map that city_place would consider, including ties."""
    found = unique_short(block, map_id)
    if found:
        return [found]
    # Reuse city_place's match by asking for the unique room. A tie returns
    # empty, so count the same candidates city_place counts.
    want = printed_exits(block)
    if not want:
        return []
    # Map glyphs split "Street of Small Gods" across the look. Match the
    # collapsed street name, not the raw glyph text.
    low = room_prose(block)
    # A neighbour named in the look is not this room. "connects to Sator
    # Square" must not place Bois's "southern edge of the square".
    low = re.sub(
        r"\b(?:connects to|connect to|leads to|lead to|towards|toward|escape from|junction with)\b.{0,60}",
        " ",
        low,
    )
    look_streets = local_streets(block)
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
        streets += re.findall(r"street of(?:\s+[a-z']+){1,3}", short)
        # The look names the street. A Quow short can add "outside a shop"
        # or "centre of", which the look does not repeat.
        if look_streets:
            # One shared street name matches every junction on that street.
            # King's Way with Speedwell Street is only the Seven Sleepers crossroads.
            if len(look_streets) > 1:
                if all(street in short for street in look_streets):
                    hits.append(room_id)
            elif any(street in short for street in look_streets):
                hits.append(room_id)
            continue
        if streets and not any(street in low for street in streets):
            continue
        named_short = len(short) >= 8 and short in low
        if words and all(word in low for word in words) and (len(words) >= 2 or named_short or streets):
            hits.append(room_id)
        elif not words and streets and any(street in low for street in streets):
            hits.append(room_id)
    return hits


def cold_city_place(block: str) -> str:
    """Place a street look that names no city and has no previous room."""
    hits = []
    maps = 0
    low = here_prose(block)
    for map_id in OUTDOOR_MAPS:
        found = city_hits(block, map_id)
        # With no city named, a shared word is not enough to choose the map.
        # The Quow short itself has to be in the look, and not only as a neighbour.
        found = [
            room_id
            for room_id in found
            if len((_rooms[room_id]["name"] or "")) >= 8
            and (_rooms[room_id]["name"] or "").lower() in low
        ]
        if found:
            maps += 1
            hits.extend(found)
    # Ankh and Genua both have Market Street. A unique Genua room is not
    # this look when another city also has that street.
    streets = local_streets(block)
    if streets:
        street_maps = 0
        for map_id in OUTDOOR_MAPS:
            if any(
                room["map_id"] == map_id and any(street in room["name"].lower() for street in streets)
                for room in _rooms.values()
            ):
                street_maps += 1
    # Short Street also exists on other maps. A single Ankh room whose short
    # and exits already matched is still this look.
    if maps == 1 and len(hits) == 1:
        return hits[0]
    if streets and street_maps > 1:
        return ""
    return ""


def city_place(block: str, map_id: int) -> str:
    """Place a room on the city named in its text.

    Quow shorts do not always match the printed opening. Sto Lat calls the
    southern market room an edge, while Quow stores it as the southern side.
    """
    hits = city_hits(block, map_id)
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
    # "to the" alone is too wide. The lobby look says "entrance to the
    # headquarters of the ... Palace Guard", and that is this room, not a
    # neighbour. A direction after "to the" is the neighbour case.
    return bool(
        re.search(
            r"\b(?:toward|towards|leads to|eventually to|door leads to|"
            r"to the (?:north|south|east|west|northeast|northwest|southeast|southwest))\b"
            r".{0,48}"
            + re.escape(phrase),
            low,
        )
    )


def _seed_block(block: str) -> str:
    """Room look text without helm and channel lines.

    A wrapped helm line can name another room, such as the centre of the
    Royal Market. That chatter is not the room the character is standing in.
    """
    kept = []
    skipping = False
    for line in (block or "").splitlines():
        low = line.lower()
        if "wispy voice comes from" in low or " tells you" in low:
            skipping = True
            continue
        if skipping and line[:1] in (" ", "\t"):
            continue
        skipping = False
        kept.append(line)
    return "\n".join(kept)


def seed(block: str) -> str:
    raw_low = " ".join(_seed_block(block).lower().split())
    # Map glyphs sit between wrapped words. "short | street" is still Short Street.
    # Glyph seeds such as the docks road still match the raw look.
    low = " ".join(re.sub(r"[^a-z0-9'\s]+", " ", raw_low).split())
    for item in SEEDS:
        phrases, map_id, short = item[0], item[1], item[2]
        if all(phrase in raw_low or phrase in low for phrase in phrases):
            # Caught Red-Handed says the south door leads to Filigree Street
            # between two shops. That names the street outside, not this room.
            if any(
                _neighbour_mention(raw_low, phrase) or _neighbour_mention(low, phrase)
                for phrase in phrases
            ):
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


def room_prose(block: str) -> str:
    """Room description with glyphs removed and spaces collapsed."""
    text = " ".join(block.split())
    at = text.lower().rfind("obvious exit")
    prose = text[:at] if at >= 0 else text
    prose = re.sub(r"[^A-Za-z'\s]+", " ", prose)
    return " ".join(prose.lower().split())


def here_prose(block: str) -> str:
    """Room prose with neighbouring streets removed.

    A Hopper Street look can say it continues to an intersection with
    Washer Way. That neighbour name is not this room.
    """
    low = room_prose(block)
    low = re.sub(
        r"\b(?:intersection with|junction with|continues?(?:\s+\w+){0,4}\s+to|towards|toward|"
        r"connects to|connect to|leads to|lead to|just to the \w+ of here)\b.{0,48}",
        " ",
        low,
    )
    # Least Gate says Pallant Street and Endless street lurk to the southwest.
    # Those names are the neighbour, not this room.
    low = re.sub(
        r"\b[a-z']+(?:\s+[a-z']+){0,3}\s+(?:street|way|road|lane|avenue|broadway)"
        r"(?:\s+and\s+[a-z']+(?:\s+[a-z']+){0,3}\s+(?:street|way|road|lane|avenue|broadway))?"
        r"\s+(?:lurk|lurks|lie|lies)\b.{0,40}\bto the "
        r"(?:north|south|east|west|northeast|northwest|southeast|southwest)\b",
        " ",
        low,
    )
    return " ".join(low.split())


def unique_short(block: str, map_id: int | None = None) -> str:
    """A Quow short that belongs to only one room and appears in this room text."""
    low = here_prose(block)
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
        if re.search(r"\b(junction of|junction with|corner of)\b.{0,60}" + re.escape(short), low):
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


# The philosophy building look prints the north and northwest doors. Quow
# records only the street exits, so a placed marker otherwise disagrees with
# the live room and the exit stall wakes.
PRINTED_DOORS = {
    "9872439711eccaeb5e9beb81ce29643037ee7dce": {"n", "nw"},
    # Esoteric Street looks print these doors. Quow records only the street exits.
    "f73e875682a33a5f841582d2c61eefd9124c82e6": {"se"},
    "f8edb1ae6d201d40368d2d4263963b18e0bedd02": {"e", "w"},
    # Southern Unreal Estate looks print north. Quow records the other exits only.
    "645b05639b21a7a62fea92786ccabdf81481eacf": {"n"},
    "77f0b9cdafa9989300899775c91c16238de5e30c": {"n"},
    "88c29751749ac1a9ca9eeaa793150348841271dc": {"n"},
}


def shop_door_exit(block: str) -> str:
    """Compass exit of the travelling shop doorway printed in this look.

    The shop moves between stops. Quow records the street exits and omits
    the doorway, so a Goose Gate look that prints south is still that room.
    """
    low = room_prose(block)
    if "curious shop" not in low:
        return ""
    match = re.search(
        r"doorway in the (north|south|east|west|northeast|northwest|southeast|southwest) wall",
        low,
    )
    if not match:
        return ""
    return COMPASS.get(match.group(1), "")


def compass_exits(room_id: str) -> set[str]:
    found = {name for name in _exits.get(room_id, {}) if name in FROM_COMPASS}
    found.update(PRINTED_DOORS.get(room_id, ()))
    return found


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
        r"\b(?:[Tt]oward|[Tt]owards|[Ll]eads to|[Ll]ead to|[Ll]eading to|[Ll]eading through to|[Ll]eads through to|[Ee]ventually to|[Jj]unction with)\b.{0,50}",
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
    prose = " ".join(prose.split())
    # Least Gate names Pallant Street as lying to the southwest. That is the
    # neighbour street, not the carriage stop. Glyphs can split "to the".
    prose = re.sub(
        r"\b[A-Za-z][A-Za-z' -]{0,40}\s+(?:Street|Way|Road|Lane|Avenue|Broadway)"
        r"(?:\s+and\s+[A-Za-z][A-Za-z' -]{0,40}\s+(?:Street|street|Way|Road|Lane|Avenue|Broadway))?"
        r"\s+(?:lurk|lurks|lie|lies)\b.{0,40}\bto the "
        r"(?:north|south|east|west|northeast|northwest|southeast|southwest)\b",
        " ",
        prose,
        flags=re.I,
    )
    prose = " ".join(prose.split())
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


def shop_look(block: str) -> bool:
    """True when the look is inside a shop rather than a house room."""
    low = " ".join((block or "").lower().split())
    return "general shop" in low or "general store" in low or "shopkeeper" in low


def stable_inside(block: str) -> bool:
    """True inside the King's Down stable. The street only mentions the building."""
    low = " ".join((block or "").lower().split())
    return "this is an old and draughty stable" in low or "draughty stable, the entire north wall" in low


def bridge_look(block: str) -> bool:
    """True when the look is standing on a bridge, not merely naming it."""
    prose = room_prose(block)
    return (
        "east end of new bridge" in prose
        or "middle of new bridge" in prose
        or "west end of new bridge" in prose
        or "supported by new bridge" in prose
        or "northern end of contract bridge" in prose
        or "southern end of contract bridge" in prose
    )


def bridge_end_fits(room_id: str, block: str) -> bool:
    """False when the look names a bridge end that this room is not."""
    prose = room_prose(block)
    short = ((_rooms.get(room_id) or {}).get("name") or "").lower()
    ends = (
        ("east end of new bridge", "east end"),
        ("middle of new bridge", "middle"),
        ("west end of new bridge", "west end"),
        ("northern end of contract bridge", "north end"),
        ("southern end of contract bridge", "south end"),
    )
    for phrase, end in ends:
        if phrase in prose and end not in short:
            return False
    return True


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
    # A bridge look names the street the bridge carries. Quow's short is the
    # bridge, and the live exits can omit the recorded down.
    if (
        "bridge" in short
        and bridge_look(block)
        and bridge_end_fits(room_id, block)
        and exits_agree(room_id, block)
    ):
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


def street_room(block: str, map_id: int | None, previous_id: str = "", command: str = "") -> str:
    """Place a named street when several rooms share its exits.

    Wharfinger Street rooms all print north and south. The walked exit from
    the previous room wins. Otherwise the nearest room on that street is used,
    so the marker does not stay on a bridge or snap to a room with a west exit.
    """
    streets = local_streets(block)
    if not streets or map_id is None:
        return ""
    exact = []
    agreed = []
    for room_id, room in _rooms.items():
        if int(room["map_id"]) != int(map_id):
            continue
        short = (room.get("name") or "").lower()
        if not any(street in short for street in streets):
            continue
        if exits_equal(room_id, block):
            exact.append(room_id)
        elif exits_agree(room_id, block) and street_fits(room_id, block):
            agreed.append(room_id)
    hits = exact or agreed
    if previous_id and command:
        nxt = (_exits.get(previous_id) or {}).get(command_exit(command))
        if nxt in hits:
            return nxt
    if len(hits) == 1:
        return hits[0]
    if not hits:
        return ""
    prev = _rooms.get(previous_id) or {}
    if prev.get("x") is None or prev.get("y") is None:
        return ""
    hits.sort(
        key=lambda rid: (
            abs(int(_rooms[rid]["x"]) - int(prev["x"])) + abs(int(_rooms[rid]["y"]) - int(prev["y"])),
            rid,
        )
    )
    return hits[0]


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


def graph_step(room_id: str, command: str) -> str:
    """Room reached by this command, or empty when Quow has no such exit."""
    load()
    exit_name = command_exit(command)
    exits = _exits.get(room_id, {})
    nxt = exits.get(exit_name) or ""
    # Shops print backward or out. Quow stores that link as the one compass exit.
    if not nxt and exit_name in ("backward", "out", "in") and len(exits) == 1:
        nxt = next(iter(exits.values()))
    if not nxt and exit_name.split()[:1] in (["enter"], ["leave"], ["go"], ["climb"]) and len(exits) == 1:
        nxt = next(iter(exits.values()))
    return nxt


def _same_walk_map(here_id: str, room_id: str, block: str) -> bool:
    """A walked step stays on this map unless the exit or the look leaves it."""
    here = _rooms.get(here_id)
    room = _rooms.get(room_id)
    if not here or not room or here["map_id"] == room["map_id"]:
        return True
    named = named_city_map(block) or named_indoor_map(block)
    if named and named == room["map_id"]:
        return True
    # Crossing from an indoor map to the street outside is a real exit.
    if here["map_id"] not in OUTDOOR_MAPS or room["map_id"] not in OUTDOOR_MAPS:
        return True
    return False


def arrival_confirms(room_id: str, block: str) -> bool:
    """True when this look can be the room the graph step reached.

    Confirmation is not a fresh identification. A shared exit is enough,
    because Quow often records an exit the live room does not print.
    """
    load()
    if not room_id or room_id not in _rooms:
        return False
    if not map_fits(room_id, block) or not city_fits(room_id, block):
        return False
    room = _rooms[room_id]
    # The prison cell prints north. Losing Street also prints north, and a
    # shared exit must not keep that street while the look is the Watch House.
    indoor = named_indoor_map(block)
    if indoor and int(room.get("map_id") or 0) != indoor:
        return False
    # Losing Street prints north, west, and east. A Djelibeybi nest shares
    # those exits, and a one-exit agree must not confirm the wrong city.
    if not street_fits(room_id, block):
        return False
    # A bridge look can print exits a neighbouring street also has. The
    # street must not confirm that look, and one bridge end must not confirm
    # the next end.
    if bridge_look(block) and (
        "bridge" not in (room.get("name") or "").lower()
        or not bridge_end_fits(room_id, block)
    ):
        wanted_bridge = printed_exits(block)
        if wanted_bridge and wanted_bridge != compass_exits(room_id):
            return False
    # The stable interior prints east, south, and west. The King's Way
    # intersection prints those plus north, and exits_agree treats that
    # one missing exit as the same room. The look names the stable.
    if stable_inside(block) and "stable" not in (room.get("name") or "").lower():
        return False
    # Quow can store a house door as east. An outdoor street look is not
    # that indoor room, even when one exit happens to match.
    if room.get("kind") == "inside":
        import hunt_loop

        if hunt_loop.outdoors(block):
            return False
    wanted = printed_exits(block)
    if not wanted:
        return True
    have = compass_exits(room_id)
    if not have:
        return False
    # Two extra printed exits are a different room. One missing exit can
    # still be a Quow omission, which exits_agree already allows.
    if len(wanted - have) > 1 and not exits_agree(room_id, block):
        return False
    if wanted == have or exits_agree(room_id, block) or follow_fits(room_id, block):
        return True
    # A shared south exit is not enough for a shop look. The living room
    # north of the west end of Elm Street also has south, plus north and up.
    name = ((_rooms.get(room_id) or {}).get("name") or "").lower()
    if shop_look(block) and "shop" not in name and "store" not in name:
        return False
    return bool(wanted & have)


def neighbour_ids(room_id: str) -> list[str]:
    """Rooms one exit away, including a reverse link and a stacked pixel."""
    found = []
    seen = {room_id}
    for dest in (_exits.get(room_id) or {}).values():
        if dest not in seen:
            found.append(dest)
            seen.add(dest)
    for src, exits in _exits.items():
        if room_id in exits.values() and src not in seen:
            found.append(src)
            seen.add(src)
    here = _rooms.get(room_id)
    if here:
        for other_id, room in _rooms.items():
            if other_id in seen:
                continue
            if room["map_id"] == here["map_id"] and room["x"] == here["x"] and room["y"] == here["y"]:
                found.append(other_id)
                seen.add(other_id)
    return found


def local_recover(room_id: str, block: str) -> str:
    """Unique neighbouring room for a missing or contradicted graph exit."""
    dests = neighbour_ids(room_id)
    exact = [
        dest
        for dest in dests
        if exits_equal(dest, block) and map_fits(dest, block) and city_fits(dest, block)
    ]
    if len(exact) == 1:
        return exact[0]
    agreed = [dest for dest in dests if arrival_confirms(dest, block)]
    if len(agreed) == 1:
        return agreed[0]
    return ""


def look_stays(room_id: str, block: str) -> bool:
    """True when a look or other non-move still describes the placed room."""
    if not room_id:
        return False
    # A seeded look names one room. Shared exits must not keep a neighbour.
    named = seed(block)
    if named and named != room_id:
        return False
    # A look that prints an exit this room lacks is a different room.
    # King's Down outside the stable prints west; the next stretch does not.
    if _missing_printed_exit(room_id, block):
        return False
    if _stays_here(room_id, block) and city_fits(room_id, block) and map_fits(room_id, block):
        return True
    if same_printed_room(block, _here.get("block") or "") and arrival_confirms(room_id, block):
        return True
    return arrival_confirms(room_id, block) and exits_agree(room_id, block)


def cold_room(block: str) -> str:
    """Place a room only when the look identifies one room and no walk is known."""
    named = named_city_map(block) or named_indoor_map(block)
    room_id = seed(block)
    if room_id and city_fits(room_id, block) and map_fits(room_id, block):
        return room_id
    room_id = unique_short(block, named)
    if room_id and city_fits(room_id, block) and map_fits(room_id, block):
        return room_id
    if named:
        room_id = city_place(block, named)
        if room_id and map_fits(room_id, block):
            return room_id
    if not named:
        room_id = cold_city_place(block)
        if room_id and map_fits(room_id, block):
            return room_id
    return ""


def room_stamp(text: str) -> str:
    """Offset of the latest completed room. A re-read of that room keeps this stamp."""
    text = text or ""
    # Lowercasing the whole console made every placement take about a second.
    window = 80000
    tail = text[-window:] if len(text) > window else text
    at = tail.lower().rfind("obvious exit")
    if at < 0:
        return "-1"
    return str(len(text) - len(tail) + at)


def _clear_here() -> None:
    _here["room_id"] = ""
    _here["block"] = ""
    _here["move"] = ""
    _here["stamp"] = ""
    _here["placed_stamp"] = ""


def hold_room(room_id: str, block: str = "") -> None:
    """Keep graph placement on a room a speedwalk has already named."""
    global _miss_key
    if not room_id:
        return
    with _LOCK:
        _miss_key = ""
        _here["room_id"] = room_id
        if block:
            _here["block"] = block
        _here["move"] = ""
        _here["stamp"] = ""
        _here["placed_stamp"] = ""


def _commit(room_id: str, block: str, command: str, stamp: str = "") -> dict | None:
    global _miss_key
    _miss_key = ""
    _here["room_id"] = room_id
    _here["block"] = block
    if command:
        _here["move"] = command
    if stamp:
        _here["stamp"] = stamp
        _here["placed_stamp"] = stamp
    return place_of(room_id)


def follow_trail(room_id: str, steps: list[str], block: str) -> str:
    """Walk earlier missed steps on the graph, then confirm the printed room."""
    cursor = room_id
    for step in steps[:-1]:
        nxt = graph_step(cursor, step)
        if not nxt:
            return ""
        cursor = nxt
    if not steps:
        return ""
    return follow(cursor, steps[-1], block)


def _missing_printed_exit(room_id: str, block: str) -> bool:
    """True when the look prints a compass exit this room does not record."""
    wanted = printed_exits(block)
    have = compass_exits(room_id)
    # The travelling shop doorway is printed only while the shop is stopped
    # here. That exit is not a different street.
    shop = shop_door_exit(block)
    if shop:
        wanted = wanted - {shop}
    if not wanted or not have or not (wanted - have):
        return False
    name = ((_rooms.get(room_id) or {}).get("name") or "").lower()
    prose = " ".join((block or "").lower().split())
    map_id = (_rooms.get(room_id) or {}).get("map_id")
    # A shared short name such as King's Down is not proof this is the room.
    # The stable street prints west, and the next King's Down room does not.
    unique = len(_by_short.get((map_id, name), [])) == 1
    if unique and name and len(name) >= 8 and name in prose:
        return False
    return True


def follow(room_id: str, command: str, block: str) -> str:
    """Take the walked exit. The look confirms that arrival or a unique neighbour."""
    load()
    nxt = graph_step(room_id, command)
    printed = printed_exits(block)
    # A graph exit can point at a room whose recorded exits do not fit, while
    # one neighbour matches the printed exits exactly. That neighbour is the
    # room the step reached. A confirming graph room still wins.
    if nxt and printed and not exits_agree(nxt, block) and not follow_fits(nxt, block):
        exact = [
            dest
            for dest in neighbour_ids(room_id)
            if exits_equal(dest, block) and map_fits(dest, block) and city_fits(dest, block)
        ]
        if len(exact) == 1:
            return exact[0]
    # A shared exit is not enough when the look prints a way out this room
    # does not have. The Palace Guard forge prints northwest, and the message
    # room next door does not, but the forge echo is northwest from the lobby.
    if nxt and arrival_confirms(nxt, block):
        if not _missing_printed_exit(nxt, block):
            return nxt
        # A named street can print one exit Quow omitted. An indoor look with
        # no street cannot borrow a neighbour that lacks a printed exit.
        if follow_fits(nxt, block) and local_streets(block):
            return nxt
    # A shared exit is not a recovery. The Palace Guard forge's southeast
    # neighbour shares northwest with the eastern courtyard, and that look
    # is two rooms away from the forge.
    recovered = local_recover(room_id, block)
    if (
        recovered
        and exits_equal(recovered, block)
        and _same_walk_map(room_id, recovered, block)
    ):
        return recovered
    other = stacked(room_id, block)
    if other and arrival_confirms(other, block):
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
    # A bridge look can print exits the street beside it also has. That
    # subset is the bridge, not the street the walk just left.
    room = _rooms.get(room_id) or {}
    if bridge_look(block) and (
        "bridge" not in (room.get("name") or "").lower()
        or not bridge_end_fits(room_id, block)
    ):
        wanted_bridge = printed_exits(block)
        if wanted_bridge and wanted_bridge != compass_exits(room_id):
            return False
    # Esoteric Street's north room prints only north and south. The next
    # room prints east and west as well. Those extra exits are a different
    # room, not a Quow omission on the two-exit stretch.
    wanted = printed_exits(block)
    have = compass_exits(room_id)
    if wanted and have and len(wanted - have) > 1 and not exits_agree(room_id, block):
        return False
    if exits_agree(room_id, block) and street_fits(room_id, block):
        return True
    room = _rooms.get(room_id) or {}
    # A bridge look can name the street it carries. Quow's short may omit
    # that street, and the look can print one exit Quow left out.
    # A street look such as Wharfinger Street is not that bridge.
    if exits_agree(room_id, block) and not local_streets((room.get("name") or "") + "."):
        if local_streets(block) and not street_fits(room_id, block):
            return False
        return True
    # Indoor looks print out, left, and right. Those are not compass exits,
    # so the printed compass set is only the part that still matches.
    if room.get("map_id") not in OUTDOOR_MAPS or room.get("kind") == "inside":
        wanted = printed_exits(block)
        have = compass_exits(room_id)
        if wanted and have and wanted <= have:
            # North from the west end of Elm Street enters a living room.
            # That room shares south with the Elm Street shop, and the shop
            # look prints only south. A shop look is not that living room.
            name = (room.get("name") or "").lower()
            if shop_look(block) and "shop" not in name and "store" not in name:
                return False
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
    # Quow can omit side exits the look prints. Keep the walked room only
    # when it is the same street and every exit Quow recorded is printed.
    if street_fits(room_id, block):
        wanted = printed_exits(block)
        have = compass_exits(room_id)
        room = _rooms.get(room_id) or {}
        streets = local_streets(block)
        short = (room.get("name") or "").lower()
        if (
            wanted
            and have
            and have <= wanted
            and streets
            and any(street in short for street in streets)
        ):
            return True
    return False


def left_indoor(block: str) -> bool:
    """True when the previous room was indoors and this look is outdoors."""
    here = _rooms.get(_here.get("room_id") or "")
    if not here or here["map_id"] in OUTDOOR_MAPS:
        return False
    import hunt_loop

    return hunt_loop.outdoors(block)


def near_room(here_id: str, room_id: str) -> bool:
    """True when room_id is the placed room or one exit away from it."""
    if not here_id or not room_id:
        return False
    if room_id == here_id:
        return True
    if room_id in (_exits.get(here_id) or {}).values():
        return True
    if here_id in (_exits.get(room_id) or {}).values():
        return True
    here = _rooms.get(here_id)
    room = _rooms.get(room_id)
    return bool(
        here
        and room
        and here["map_id"] == room["map_id"]
        and here["x"] == room["x"]
        and here["y"] == room["y"]
    )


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
    # A stall or tent is entered with the printed phrase, not a compass step.
    if word in ("enter", "leave", "go", "climb"):
        return cmd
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
    global _miss_key, _replay_at
    load()
    if not block:
        return None
    stamp = room_stamp(text)
    # advance() places the room, then stamp() reads the same console again.
    # Following that move a second time walks the marker one room past the character.
    if (
        _here["room_id"]
        and _here.get("stamp") == stamp
        and stamp != "-1"
        and _here.get("placed_stamp") == stamp
    ):
        return place_of(_here["room_id"])
    if (
        block == _here["block"]
        and _here["room_id"]
        and arrival_confirms(_here["room_id"], block)
    ):
        _here["stamp"] = stamp
        return place_of(_here["room_id"])
    # Chatter after the exits lengthens the same room block. That is not a new arrival.
    if (
        _here["room_id"]
        and _here["block"]
        and block.startswith(_here["block"])
        and arrival_confirms(_here["room_id"], block)
    ):
        _here["block"] = block
        return place_of(_here["room_id"])
    command = last_command(text) or ""
    walked = block_walk(block)
    step = walked or (command if command and room_step(command) else "")
    room_id = ""
    # A look reprints the room already reached. Following the earlier move
    # again would walk the marker off that room.
    if _here["room_id"] and not step and look_stays(_here["room_id"], block):
        return _commit(_here["room_id"], block, command, stamp)
    # A successful move follows the exit from the room already placed.
    # The look confirms that neighbour. It does not pick another street.
    if _here["room_id"] and step:
        room_id = follow(_here["room_id"], step, block)
        if not room_id and not arrival_confirms(_here["room_id"], block):
            steps = recent_room_moves(text)
            if steps and (steps[-1] == step or steps[-1] == command):
                for width in (2, 3):
                    if len(steps) >= width:
                        room_id = follow_trail(_here["room_id"], steps[-width:], block)
                        if room_id:
                            break
        if room_id and not near_room(_here["room_id"], room_id) and not left_indoor(block):
            room_id = ""
        if room_id:
            return _commit(room_id, block, command, stamp)
        # The walked exit did not land. Replay the recent walk from the
        # room already placed, then accept only a confirming arrival.
        miss = place_key(block) + "\n" + ",".join(sorted(printed_exits(block))) + "\n" + step
        if miss and miss == _miss_key:
            return None
        if time.time() - _replay_at < 2.0:
            _miss_key = miss
            return None
        _replay_at = time.time()
        replay(text, last_command)
        if _here["room_id"] and arrival_confirms(_here["room_id"], block):
            return _commit(_here["room_id"], block, command, stamp)
        _miss_key = miss
        _clear_here()
        return None
    # No placed room, or a look that no longer fits. A unique neighbour can
    # recover an involuntary step. Otherwise only a unique cold look places.
    if _here["room_id"] and not step:
        room_id = local_recover(_here["room_id"], block)
        if room_id:
            return _commit(room_id, block, command, stamp)
    # A cold look can name the next street. Walk the recent moves before
    # trusting that name, or the marker lands on the neighbour.
    if not _here["room_id"] and (">> '" in text or '>> "' in text):
        miss = place_key(block) + "\n" + ",".join(sorted(printed_exits(block))) + "\n" + (command or "")
        if not (miss and miss == _miss_key) and time.time() - _replay_at >= 2.0:
            _replay_at = time.time()
            replay(text, last_command)
            if _here["room_id"] and (
                arrival_confirms(_here["room_id"], block) or look_stays(_here["room_id"], block)
            ):
                return _commit(_here["room_id"], block, command, stamp)
            _clear_here()
    if not _here["room_id"]:
        room_id = cold_room(block)
        if room_id:
            return _commit(room_id, block, command, stamp)
    miss = place_key(block) + "\n" + ",".join(sorted(printed_exits(block))) + "\n" + (command or "")
    if miss and miss == _miss_key:
        return None
    if time.time() - _replay_at < 2.0:
        _miss_key = miss
        return None
    _replay_at = time.time()
    if _here["room_id"] and not look_stays(_here["room_id"], block):
        _clear_here()
    replay(text, last_command)
    if _here["room_id"] and (
        arrival_confirms(_here["room_id"], block) or look_stays(_here["room_id"], block)
    ):
        return _commit(_here["room_id"], block, command, stamp)
    room_id = cold_room(block)
    if room_id and (not _here["room_id"] or near_room(_here["room_id"], room_id) or room_id == _here["room_id"]):
        return _commit(room_id, block, command, stamp)
    _miss_key = miss
    if _here["room_id"] and not arrival_confirms(_here["room_id"], block):
        _clear_here()
    return None


def _exit_at(text: str, end: int | None = None) -> int:
    """Last 'obvious exit' before end, without lowercasing the whole console."""
    stop = len(text) if end is None else max(0, end)
    at = text.rfind("obvious exit", 0, stop)
    if at >= 0:
        return at
    at = text.rfind("Obvious exit", 0, stop)
    if at >= 0:
        return at
    # A colour code can split the phrase. Search back through growing tails only.
    span = 80000
    while span < stop and span <= 2000000:
        start = max(0, stop - span)
        chunk = text[start:stop]
        found = chunk.lower().rfind("obvious exit")
        if found >= 0:
            return start + found
        if start == 0:
            return -1
        span *= 2
    return -1


def replay_source(text: str) -> str:
    """Console slice that still starts before the latest room arrival."""
    if len(text) <= 48000:
        return text
    # Lowercasing the whole console made every missed placement take seconds.
    window = text[-120000:]
    base = len(text) - len(window)
    at = _exit_at(window)
    if at < 0:
        return text[-48000:]
    echo = window.rfind(">> ", 0, at)
    start = echo if echo >= 0 else max(0, at - 8000)
    # Include the previous room that printed exits. The command just before
    # this arrival may be a look, consider, or alias, not that room.
    exits = 0
    cursor = at
    while exits < 2 and cursor > 0:
        prev = _exit_at(window, cursor)
        if prev < 0:
            break
        exits += 1
        cursor = prev
        prev_echo = window.rfind(">> ", 0, prev)
        if prev_echo >= 0:
            start = min(start, prev_echo)
    # Keep the usual short tail when that tail still contains these rooms.
    floor = max(0, len(window) - 48000)
    if start > floor:
        start = floor
    cut = window.rfind("\n", 0, start)
    if cut >= 0:
        start = cut + 1
    return text[base + start :]


def replay(text: str, last_command) -> None:
    """Walk recent arrivals on the exit graph and keep the last confirmed room."""
    load()
    # A fixed 48,000-character cut can start in the middle of the current
    # room and drop the arrival command. Replay from before that arrival.
    plain_tail = replay_source(text)
    # hunt_loop is imported lazily so this module can load the database alone.
    import hunt_loop

    plain = hunt_loop.plain(plain_tail)
    parts = re.split(r"(?=>> (?:'|\"))", plain)
    pending = ""
    aliases = {}
    alias_steps = []
    for part in parts:
        match = re.match(r">> (?:'([^']+)'|\"([^\"]+)\")", part)
        if match:
            pending = (match.group(1) or match.group(2) or "").strip()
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
        # look northwest prints the next room. That is not an arrival.
        if look_through(pending):
            continue
        stepped = room_step(pending)
        for room_part in _room_slices(part):
            step = pending
            if alias_steps:
                step = alias_steps.pop(0)
                stepped = room_step(step)
            room_id = ""
            if _here["room_id"] and stepped:
                room_id = follow(_here["room_id"], step, room_part)
                if room_id and not near_room(_here["room_id"], room_id) and not left_indoor(room_part):
                    room_id = ""
            elif _here["room_id"] and not stepped:
                if look_stays(_here["room_id"], room_part):
                    room_id = _here["room_id"]
                else:
                    room_id = local_recover(_here["room_id"], room_part)
            if not room_id and not _here["room_id"]:
                room_id = cold_room(room_part)
            if room_id and not arrival_confirms(room_id, room_part) and not (
                not stepped and look_stays(room_id, room_part)
            ):
                room_id = ""
            if room_id:
                _here["room_id"] = room_id
                _here["block"] = room_part
                if step:
                    _here["move"] = step
            elif stepped and _here["room_id"]:
                # A walked step that cannot be placed must not keep the old room
                # and then guess a later look from somewhere else on the map.
                _clear_here()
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


def city_path(start_id: str, dest_id: str, map_ids) -> list[str] | None:
    """Shortest walk that stays on the given city maps. Never falls back off them."""
    from collections import deque

    load()
    allowed = {int(map_id) for map_id in map_ids}
    if not start_id or not dest_id or start_id not in _rooms or dest_id not in _rooms:
        return None
    if int(_rooms[start_id]["map_id"]) not in allowed or int(_rooms[dest_id]["map_id"]) not in allowed:
        return None
    if start_id == dest_id:
        return []
    queue = deque([(start_id, [])])
    seen = {start_id}
    while queue:
        room_id, path = queue.popleft()
        for exit_name, nxt in _exits.get(room_id, {}).items():
            if nxt in seen or nxt not in _rooms:
                continue
            if int(_rooms[nxt]["map_id"]) not in allowed:
                continue
            command = exit_command(exit_name)
            low = command.lower()
            if low.startswith("journey") or low in {"embark", "disembark", "board"}:
                continue
            seen.add(nxt)
            step = path + [command]
            if nxt == dest_id:
                return step
            queue.append((nxt, step))
    return None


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
