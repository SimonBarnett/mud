"""Place Barleyfold on a Daftjunk city map and crop the spectator minimap.

Coordinates come from dbo.daftjunk_room. A room is placed only when the
match is unique. This module does not send Discworld commands.
"""
from __future__ import annotations

import io
import re
import threading
from pathlib import Path

from PIL import Image, ImageDraw

import daftjunk_rooms
import disc_db
import hunt_loop
import quow_map
import room_map
import route_graph

ROOT = Path(__file__).resolve().parent
CROP = 126
STEP = {
    "north": (0, -1),
    "south": (0, 1),
    "east": (1, 0),
    "west": (-1, 0),
    "northeast": (1, -1),
    "northwest": (-1, -1),
    "southeast": (1, 1),
    "southwest": (-1, 1),
}
CITY_HINTS = (
    ("Bes_Pelargic", ("bes pelargic", "rhinu road", "ming lane", "phoenix avenue")),
    ("Djelibeybi", ("djelibeybi", "djel ")),
    ("Genua", ("genua",)),
    ("Sto_Lat", ("sto lat", "sto-lat")),
    ("Ramtops", ("ramtops", "lancre", "slice")),
    ("Ankh-Morpork", ("ankh-morpork", "ankh morpork", "tenth egg", "filigree", "broadway")),
)
SOURCE = "https://dw.daftjunk.com/show.php"

_rooms: dict[str, list[dict]] = {}
_fix = {"map": "", "x": None, "y": None, "room": ""}
# A speedwalk already knows the rooms. Step that list as each room prints.
_route = {"key": "", "rooms": [], "i": 0}
# Spectator serves the minimap from several threads. Placement state is
# shared, so one locate must finish before another starts.
_LOCK = threading.RLock()
_outdoor = {"map": "", "x": None, "y": None, "room": ""}
_crop_key = None
_crop_png = b""
INDOOR_MAP = "AM_Buildings"
INDOOR_MAPS = {
    "AM_Warriors",
    "AM_TOSG",
    "AM_Temples",
    "AM_Thieves",
    "AM_Assassins",
    "AM_Unseen_University",
    "AM_Fools",
    "AM_Non-Player_Guilds",
    "AM_Buildings",
    "AM_Isle_of_Gods",
    "AM_Watch_House",
    "AM_Cruets",
    "AM_Docks",
    "BP_Buildings",
    "BP_Estates",
    "BP_Ninja",
    "SL_Sewers",
    "SL_Wizards",
    "SL_Cabbages",
    "DJB_Wizards",
    "Ephebe_Under",
    "Mano_Rossa",
}
INDOOR_HINTS = (
    ("AM_Warriors", (
        "palace guard",
        "weapon masters",
        "sergeant bacchus",
        "corporal shiggs",
        "robert hatchett",
    )),
    ("AM_Buildings", (
        "magical supplies emporium",
        "hobliet the unnecessary",
        "emporium tea shoppe",
        "patrician's palace",
        "ankh-morpork council",
        "apex club",
        "flintwick",
        "milords",
        "miladies",
    )),
    ("AM_Thieves", ("thieves' guild", "thieves guild")),
    ("AM_Assassins", ("assassins' guild", "assassins guild", "conlegium sicariorum")),
    ("AM_Unseen_University", ("unseen university",)),
    ("AM_Fools", ("fools' guild", "fools guild")),
    ("AM_TOSG", ("temple of small gods", "blind io")),
    ("AM_Temples", ("pishe", "temple of",)),
    ("AM_Non-Player_Guilds", (
        "alchemists' guild",
        "bankers' guild",
        "butchers' guild",
        "merchants' guild",
        "musicians' guild",
    )),
    ("AM_Watch_House", ("pseudopolis yard", "watch house", "watchman's guild")),
    ("AM_Isle_of_Gods", ("isle of gods", "royal art museum", "the dysk")),
    ("AM_Cruets", ("salt shaker", "pepper pot")),
    ("AM_Docks", ("underdock", "ankh river")),
    ("BP_Buildings", ("hall of records", "language institute", "culture institute", "red tower")),
    ("BP_Ninja", ("ninja guild",)),
    ("SL_Sewers", ("sto lat sewer", "sto-lat sewer")),
    ("SL_Wizards", ("academy of artificers",)),
    ("SL_Cabbages", ("cabbage warehouse",)),
    ("DJB_Wizards", ("institute of illusory learning",)),
    ("Ephebe_Under", ("ephebe underground",)),
    ("Mano_Rossa", ("mano rossa",)),
)


def rooms(map_name: str) -> list[dict]:
    if map_name not in _rooms:
        loaded = daftjunk_rooms.load_rooms(map_name)
        if not loaded and map_name in INDOOR_MAPS:
            loaded = indoor_glyphs(map_name)
        elif not loaded:
            daftjunk_rooms.ensure_files()
            loaded = daftjunk_rooms.rooms_for(map_name)
            daftjunk_rooms.save_rooms(map_name, loaded)
        if map_name == "Ankh-Morpork":
            # Dock Road, Fish Dock, Ankh Bridge, and Misbegot Bridge circles
            # sit on the river, so the detector rejects their stained interiors.
            for x, y in (
                (256, 479), (270, 479), (396, 479), (410, 479), (424, 479),
                (270, 493), (354, 493), (368, 493), (382, 493), (438, 493),
                (256, 507), (270, 507), (284, 507), (312, 507), (326, 507),
                (340, 507), (382, 507), (452, 507), (466, 507), (480, 507),
                (494, 507), (508, 507),
                (298, 521), (480, 521),
                (298, 535), (410, 535), (424, 535), (480, 535), (536, 535),
                (298, 549), (368, 549), (396, 549), (438, 549), (480, 549),
                (508, 549), (522, 549),
                (312, 563), (368, 563), (382, 563), (452, 563), (466, 563),
                (494, 563),
                (270, 577), (312, 577), (340, 577), (354, 577),
                (256, 591), (270, 591), (284, 591), (298, 591), (312, 591),
                (326, 591),
                (340, 354),
                (18, 493), (31, 493), (46, 493), (59, 493),
                (43, 459), (46, 465), (60, 465), (60, 479), (74, 479),
                (88, 465), (102, 465), (116, 465), (130, 465), (144, 465),
                (144, 437), (144, 451), (158, 451), (172, 451),
                (88, 479),
                (88, 493), (102, 493), (116, 493), (130, 493), (144, 493),
                (158, 493), (172, 493),
                (88, 507), (144, 507),
                (228, 466), (228, 480), (242, 480), (256, 466),
                (256, 452), (270, 452), (284, 452),
                (718, 18), (718, 4), (746, 32), (732, 18), (718, 0),
                (236, 152),
                (550, 18),
                (1096, 452),
                (1012, 452),
                (998, 466),
                (998, 480),
                (984, 494),
                # Spa Lane enters The Tump on brown circles the green fill hides.
                (1040, 256), (1068, 256), (1096, 256), (1110, 256),
                (1012, 242), (1026, 242), (1082, 242), (1124, 242),
                (998, 228), (1138, 228),
                (984, 214), (1040, 214), (1054, 214), (1138, 214),
                (1026, 200), (1068, 200), (1124, 200),
                (1096, 298), (1110, 284), (1124, 284),
                (1026, 158), (1124, 158),
                (1012, 172), (1054, 172), (1068, 172), (1082, 172), (1124, 172),
                (1012, 186), (1054, 186), (1068, 186), (1082, 186), (1110, 186),
                # Seven Sleepers is drawn as a line with no circles between Salis Street and Chrono.
                (620, 452), (634, 452), (648, 452), (662, 452),
                (676, 452), (690, 452), (704, 452),
                # Maudlin Bridge circles are hidden by the blue bridge glyph and the river.
                (816, 480), (816, 494), (816, 508),
                # Pleaders Row curves southeast onto The Willows. The detector missed these river-bank circles.
                (830, 522), (844, 522), (858, 536), (858, 550),
            ):
                if not any(
                    room["kind"] == "circle"
                    and abs(room["x"] - x) <= 4
                    and abs(room["y"] - y) <= 4
                    for room in loaded
                ):
                    loaded.append(
                        {
                            "map": map_name,
                            "x": x,
                            "y": y,
                            "kind": "circle",
                            "name": None,
                            "shop_id": None,
                        }
                    )
        if map_name == "AM_Docks":
            # Connecting lines hide these underdock circles from the detector.
            for x, y in ((76, 20), (90, 6), (832, 76)):
                if not any(abs(room["x"] - x) <= 4 and abs(room["y"] - y) <= 4 for room in loaded):
                    loaded.append(
                        {
                            "map": map_name,
                            "x": x,
                            "y": y,
                            "kind": "circle",
                            "name": None,
                            "shop_id": None,
                        }
                    )
        if map_name == "Ankh-Morpork":
            # The colour keys are drawn as squares. Those glyphs are not rooms.
            loaded = [
                room
                for room in loaded
                if not legend_glyph(int(room["x"]), int(room["y"]))
            ]
        _rooms[map_name] = loaded
    return _rooms[map_name]


def legend_glyph(x: int, y: int) -> bool:
    """True for an Ankh-Morpork colour-key square, not a room."""
    if x >= 1160 and y >= 1135:
        return True
    if x <= 90 and y <= 200:
        return True
    if x <= 220 and y >= 1140:
        return True
    if x >= 1180 and y <= 80:
        return True
    return False


def indoor_glyphs(map_name: str) -> list[dict]:
    """Circle and square centres from an indoor map PNG. Indoor maps have no shop links."""
    image_path = daftjunk_rooms.map_path(map_name)
    if not Path(image_path).exists():
        image_path = str(ROOT / "daftjunk" / (map_name + ".png"))
    image = daftjunk_rooms.Image.open(image_path).convert("RGB")
    found = []
    for x, y, color in daftjunk_rooms.find_circles(image):
        found.append({"map": map_name, "x": x, "y": y, "kind": "circle", "color": color, "name": None, "shop_id": None})
    for x, y, color in daftjunk_rooms.find_squares(image):
        found.append({"map": map_name, "x": x, "y": y, "kind": "square", "color": color, "name": None, "shop_id": None})
    return found


def indoor_fix(fix: dict | None = None) -> bool:
    """True when the saved fix is on an indoor map.

    Quow stores display names such as AM Temples. INDOOR_MAPS uses AM_Temples.
    """
    fix = _fix if fix is None else fix
    quow_map.load()
    room = quow_map._rooms.get(fix.get("room_id") or "")
    if room:
        return int(room["map_id"]) not in quow_map.OUTDOOR_MAPS
    name = str(fix.get("map") or "")
    if not name:
        return False
    if name in INDOOR_MAPS or name.replace(" ", "_") in INDOOR_MAPS:
        return True
    for map_id, (label, _image) in quow_map.MAPS.items():
        if label == name:
            return map_id not in quow_map.OUTDOOR_MAPS
    return False


def city_for(text: str) -> str:
    low = quow_map.city_text(text)
    for name, hints in CITY_HINTS:
        # "Genuan castle" is an Ankh-Morpork street description, not Genua.
        if any(re.search(r"\b" + re.escape(hint) + r"\b", low) for hint in hints):
            return name
    if _fix["map"] and _fix["map"] not in INDOOR_MAPS:
        return _fix["map"]
    return "Ankh-Morpork"


def shop_match(map_name: str, text: str) -> dict | None:
    low = " ".join(text.lower().split())
    hits = []
    for room in rooms(map_name):
        name = str(room.get("name") or "").lower().strip()
        if len(name) >= 8 and name in low:
            hits.append(room)
    if len(hits) == 1:
        return hits[0]
    return None


def prefer_kind(block: str) -> str:
    """Street arrivals prefer circles. A shop interior prefers a square."""
    low = " ".join(block.lower().split())
    if (
        "entrance hall" in low
        or "magical supplies emporium" in low
        or "ground floor hallway" in low
        or "first floor landing" in low
    ):
        return "square"
    parsed = room_map.room_from_block(block)
    street = (parsed or {}).get("street_name") or ""
    # A street named only as a neighbouring exit is not the current street.
    if street and street.lower() not in low.split(" is ")[0]:
        if f"{street.lower()} is west" in low or f"{street.lower()} is east" in low:
            street = ""
    if street:
        return "circle"
    # A street can mention a nearby shop. The outdoor room itself is still a circle.
    if hunt_loop.outdoors(block) and "there is one obvious exit" not in low:
        return "circle"
    if "shop" in low or "store" in low or "armoury" in low or "there is one obvious exit" in low:
        return "square"
    return ""


def snap(map_name: str, x: int, y: int, direction: str, kind: str = "") -> dict | None:
    """Nearest unique glyph ahead of (x, y) in the walked direction."""
    step = STEP.get(direction)
    if not step:
        return None
    # The canal road east of The Soake is not drawn as circles, and the
    # north exit from the dock road bends onto that corner.
    if map_name == "Ankh-Morpork" and direction == "north" and (x, y) == (256, 466):
        return next(room for room in rooms(map_name) if room["x"] == 242 and room["y"] == 452)
    if map_name == "Ankh-Morpork" and direction == "east" and (x, y) == (242, 452):
        return next(room for room in rooms(map_name) if room["x"] == 256 and room["y"] == 452)
    # Prouts is drawn east-west here, while the street exit is northeast.
    prouts = {
        (634, 410): (648, 410),
        (648, 410): (662, 410),
        (662, 410): (676, 410),
        (676, 410): (690, 410),
    }
    if map_name == "Ankh-Morpork" and direction == "northeast" and (x, y) in prouts:
        nx, ny = prouts[(x, y)]
        return next(room for room in rooms(map_name) if room["x"] == nx and room["y"] == ny)
    # Park Lane is drawn north-south here, while this exit is northwest.
    if map_name == "Ankh-Morpork" and direction == "northwest" and (x, y) == (718, 312):
        return next(room for room in rooms(map_name) if room["x"] == 718 and room["y"] == 298)
    if map_name == "Ankh-Morpork" and direction == "northwest" and (x, y) == (732, 158):
        return next(room for room in rooms(map_name) if room["x"] == 732 and room["y"] == 144)
    if map_name == "Ankh-Morpork" and direction == "northwest" and (x, y) == (732, 144):
        return next(room for room in rooms(map_name) if room["x"] == 732 and room["y"] == 133)
    if map_name == "Ankh-Morpork" and direction == "north" and (x, y) == (718, 32):
        return next(room for room in rooms(map_name) if room["x"] == 718 and room["y"] == 18)
    if map_name == "Ankh-Morpork" and direction == "north" and (x, y) == (718, 18):
        return next(room for room in rooms(map_name) if room["x"] == 718 and room["y"] == 4)
    # Spa Lane is drawn east-west here. The live exits are northwest and southeast.
    if map_name == "Ankh-Morpork" and direction == "northwest" and (x, y) == (1082, 298):
        return next(room for room in rooms(map_name) if room["x"] == 1068 and room["y"] == 298)
    if map_name == "Ankh-Morpork" and direction == "southeast" and (x, y) == (1068, 298):
        return next(room for room in rooms(map_name) if room["x"] == 1082 and room["y"] == 298)
    # Chrono curves southwest here, while the live exit is south.
    if map_name == "Ankh-Morpork" and direction == "south" and (x, y) == (676, 634):
        return next(room for room in rooms(map_name) if room["x"] == 662 and room["y"] == 648)
    # Turnwise southeast of here meets the Maul. The next circle is 970,816;
    # 956,830 is the same distance and used to tie.
    if map_name == "Ankh-Morpork" and direction == "southeast" and (x, y) == (942, 802):
        return next(room for room in rooms(map_name) if room["x"] == 970 and room["y"] == 816)
    length = (step[0] * step[0] + step[1] * step[1]) ** 0.5
    ux, uy = step[0] / length, step[1] / length
    scored = []
    for room in rooms(map_name):
        dx = room["x"] - x
        dy = room["y"] - y
        if dx == 0 and dy == 0:
            continue
        # A diagonal step has to change both map axes. A due-north circle
        # is otherwise close enough to steal a northeast step.
        if step[0] and dx * step[0] <= 0:
            continue
        if step[1] and dy * step[1] <= 0:
            continue
        ahead = dx * ux + dy * uy
        if ahead <= 0:
            continue
        dist = (dx * dx + dy * dy) ** 0.5
        # Street rooms sit close together. A shop can sit farther off its street.
        if dist > 90:
            continue
        align = ahead / dist
        # 0.55 also accepts a due-south glyph for a southeast step.
        if align < 0.62:
            continue
        scored.append((align, dist, room))
    if kind:
        preferred = [item for item in scored if item[2]["kind"] == kind or (kind == "square" and item[2]["kind"] == "shop")]
        if preferred:
            scored = preferred
    # A diagonal street step is about 20 pixels, so 18 misses the next room
    # and a farther glyph that happens to line up wins.
    close = [item for item in scored if item[1] <= 22 and item[0] >= 0.65]
    strong = [item for item in scored if item[0] >= 0.80]
    # The next street room is often one short step away, even when that step
    # is not exactly on the compass line. Farther glyphs are used only when
    # no close room is ahead.
    scored = close or strong or scored
    if not scored:
        return None
    scored.sort(key=lambda item: item[1])
    if len(scored) > 1 and scored[1][1] - scored[0][1] < 2:
        # A nearer glyph only wins when it is also the better aligned room.
        # Myrtle Street's next circle is a true diagonal, while a closer
        # side street sits just under 2 pixels away and used to tie.
        if scored[1][0] >= scored[0][0] + 0.08:
            return scored[1][2]
        if scored[0][0] >= scored[1][0] + 0.08:
            return scored[0][2]
        return None
    return scored[0][2]


_ECHO = re.compile(r">> (?:'([^']*)'|\"([^\"]*)\")")
_SHORT_MOVE = {
    "n": "north",
    "s": "south",
    "e": "east",
    "w": "west",
    "ne": "northeast",
    "nw": "northwest",
    "se": "southeast",
    "sw": "southwest",
    "u": "up",
    "d": "down",
}
_ROOM_CHANGE = (
    set(STEP)
    | {"up", "down", "out", "in", "enter", "leave", "go", "climb", "backward", "left", "right"}
    | set(_SHORT_MOVE)
)
_LOOK_THROUGH = set(STEP) | {"up", "down", "out", "in", "backward", "left", "right"} | set(_SHORT_MOVE)
_MOVE_TAIL = 250000
_ALIAS_DEF = re.compile(r"alias\s+(\S+)\s+(.+)$", re.I)


def _echo_command(plain: str, at: int) -> str:
    echo_start = plain.rfind(">> ", 0, at)
    if echo_start < 0:
        return ""
    end = plain.find("\n", echo_start)
    line = plain[echo_start : end if end >= 0 else echo_start + 120]
    match = _ECHO.search(line)
    if not match:
        return ""
    return (match.group(1) or match.group(2) or "").strip().lower()


def _look_through(cmd: str) -> bool:
    """True when look printed a neighbouring room rather than this one."""
    parts = cmd.split()
    return len(parts) == 2 and parts[0] in ("look", "l", "glance") and parts[1] in _LOOK_THROUGH


def _move_word(cmd: str) -> str:
    """Room-changing command, with short directions written out."""
    low = cmd.strip().lower()
    if not low:
        return ""
    if low in _SHORT_MOVE:
        return _SHORT_MOVE[low]
    if low in STEP or low in ("up", "down", "out", "in", "backward", "left", "right"):
        return low
    word = low.split()[0]
    if word in ("enter", "leave", "go", "climb"):
        return low
    return ""


def _movement_aliases(plain: str) -> dict[str, list[str]]:
    """Aliases whose expansion is only room-changing steps."""
    found: dict[str, list[str]] = {}
    for match in _ECHO.finditer(plain):
        cmd = (match.group(1) or match.group(2) or "").strip()
        defined = _ALIAS_DEF.match(cmd)
        if not defined:
            continue
        name = defined.group(1).lower()
        steps = []
        usable = True
        for step in defined.group(2).split(";"):
            step = step.strip().lower()
            if not step:
                continue
            move = _move_word(step)
            if not move or "$" in step:
                usable = False
                break
            steps.append(move)
        if usable and steps:
            found[name] = steps
        else:
            found.pop(name, None)
    return found


def _rooms_completed(plain: str, start: int, end: int) -> int:
    """Finished rooms printed in plain[start:end], ignoring look-through."""
    count = 0
    pos = start
    low = plain.lower()
    while True:
        at = low.find("obvious exit", pos)
        if at < 0 or at >= end:
            break
        if _look_through(_echo_command(plain, at)):
            pos = at + 1
            continue
        stop = plain.find(".", at)
        if stop < 0 or stop >= end:
            break
        count += 1
        pos = stop + 1
    return count


def _alias_step(plain: str, echo_end: int, steps: list[str]) -> str:
    """Step that printed the latest room of a semicolon movement alias."""
    nxt = plain.find(">> ", echo_end)
    end = nxt if nxt >= 0 else len(plain)
    count = _rooms_completed(plain, echo_end, end)
    if count <= 0 or not steps:
        return ""
    return steps[min(count, len(steps)) - 1]


def _move_plain(text: str) -> str:
    tail = text[-_MOVE_TAIL:] if len(text) > _MOVE_TAIL else text
    return hunt_loop.plain(tail)


def _room_tail(text: str, window: int = 80000) -> str:
    """Console slice that still contains the latest room, without the whole log."""
    if len(text) <= window:
        return text
    tail = text[-window:]
    if "obvious exit" in tail or "obvious exit" in tail.lower():
        return tail
    at = quow_map._exit_at(text)
    if at < 0:
        return tail
    start = max(0, at - window)
    if len(text) - start > 2000000:
        start = len(text) - 2000000
    return text[start:]


def room_block(text: str) -> str:
    # The live room is at the end of the console. Plain on the whole log is slow.
    # A long fight can push that room past the usual tail, and the marker must
    # still follow the next move.
    tail = _room_tail(text)
    plain = hunt_loop.plain(tail)
    at = plain.lower().rfind("obvious exit")
    if at < 0:
        return ""
    # look south prints the next room. That is not where the character is standing.
    while at >= 0 and _look_through(_echo_command(plain, at)):
        at = plain.lower().rfind("obvious exit", 0, at)
    if at < 0:
        return ""
    # The exits sentence can wrap, so the closing period may be on the next line.
    stop = plain.find(".", at)
    if stop < 0:
        return ""
    # A later fight, consider, or look leaves this room current. A later move
    # means the next room has not arrived, so keep the previous placement.
    aliases = _movement_aliases(plain)
    for match in _ECHO.finditer(plain, stop):
        cmd = (match.group(1) or match.group(2) or "").strip().lower()
        if _move_word(cmd) or cmd in aliases:
            # A blocked move leaves the character in the room already printed.
            # Jonas refusing the vault door is one such stop.
            after = plain[match.end():].lower()
            if "obvious exit" in after:
                return ""
            failed = (
                "intercepts you" in after
                or "can't go" in after
                or "cannot go" in after
                or "doesn't work" in after
                or "it costs" in after
                or "the door is closed" in after
                or "is closed" in after
            )
            if failed:
                continue
            return ""
    nxt = plain.find(">> ", stop)
    # An alias such as Maintain prints many rooms after one echo. Keep only
    # the latest room, otherwise an earlier seed such as the Palace Guard
    # lobby stays matched for the whole walk.
    prev = plain.lower().rfind("obvious exit", 0, at)
    if prev >= 0:
        prev_stop = plain.find(".", prev)
        room_start = prev_stop + 1 if prev_stop >= 0 else max(0, at - 2500)
    else:
        room_start = max(0, at - 2500)
    echo_start = plain.rfind(">> ", 0, at)
    start = room_start
    if echo_start >= room_start:
        cmd = _echo_command(plain, at)
        aliases = _movement_aliases(plain)
        # A password, list, or other non-room echo is not the start of this room.
        if _move_word(cmd) or cmd.split()[:1] in (["look"], ["l"]) or cmd in aliases:
            start = echo_start
        else:
            start = max(room_start, at - 1800)
            # Login prints the room after "Queued command: look", with no move echo.
            queued = plain.lower().rfind("queued command: look", 0, at)
            if queued >= 0:
                newline = plain.find("\n", queued)
                if newline >= 0:
                    start = max(start, newline + 1)
    end = nxt if nxt >= 0 else len(plain)
    block = plain[start:end]
    return _without_panels(block)


def _without_panels(block: str) -> str:
    """Drop skills and score printed ahead of the room.

    A pager blank is not a move, so the room slice can start inside a skills
    or score panel. Score names the Palace Guard, and that is not the room.
    """
    low = block.lower()
    exit_at = low.rfind("obvious exit")
    if exit_at < 0:
        return block
    cut = 0
    logged = low.rfind("have logged in", 0, exit_at)
    if logged >= 0:
        newline = block.find("\n", logged)
        if newline >= 0:
            cut = max(cut, newline + 1)
    fence = block.rfind("====", 0, exit_at)
    if fence >= 0:
        newline = block.find("\n", fence)
        if newline >= 0:
            cut = max(cut, newline + 1)
    return block[cut:] if cut else block


def last_direction(text: str) -> str:
    plain = _move_plain(text)
    aliases = _movement_aliases(plain)
    found = ""
    alias_end = -1
    alias_steps: list[str] = []
    for match in _ECHO.finditer(plain):
        cmd = (match.group(1) or match.group(2) or "").strip().lower()
        move = _move_word(cmd)
        if move and move not in ("go", "climb"):
            found = move
            alias_steps = []
        elif cmd in aliases:
            # The alias echo is the walk. Its rooms arrive without their own echoes.
            found = ""
            alias_end = match.end()
            alias_steps = aliases[cmd]
        elif cmd:
            # A later look or other command means the walked step is no longer fresh.
            found = ""
            alias_steps = []
    if alias_steps:
        return _alias_step(plain, alias_end, alias_steps)
    return found


def previous_move(text: str) -> str:
    """Last room-changing command, even when a look or fight followed it."""
    plain = _move_plain(text)
    aliases = _movement_aliases(plain)
    found = ""
    alias_end = -1
    alias_steps: list[str] = []
    for match in _ECHO.finditer(plain):
        cmd = (match.group(1) or match.group(2) or "").strip().lower()
        move = _move_word(cmd)
        if move:
            found = move
            alias_steps = []
        elif cmd in aliases:
            found = ""
            alias_end = match.end()
            alias_steps = aliases[cmd]
    if alias_steps:
        return _alias_step(plain, alias_end, alias_steps)
    return found


def arrival_command(block: str, text: str) -> str:
    """Direction that printed this room, even if a later list or look followed."""
    match = re.match(r">> (?:'([^']*)'|\"([^\"]*)\")", block.lstrip())
    if match:
        cmd = (match.group(1) or match.group(2) or "").strip().lower()
        move = _move_word(cmd)
        if move:
            return move
        # A speedwalk alias prints each room after one echo. Follow that step.
        if cmd:
            plain = hunt_loop.plain(text[-80000:] if len(text) > 80000 else text)
            if cmd in _movement_aliases(plain):
                return previous_move(text)
            # A list, login, or look is not a new step.
            return ""
    # A login look prints the room with no move echo. The south from before
    # quit is not this arrival.
    plain = hunt_loop.plain(text[-80000:] if len(text) > 80000 else text)
    low = plain.lower()
    login_at = max(low.rfind("do come again"), low.rfind("enter password"), low.rfind("inventory regeneration"))
    move_at = -1
    for match in _ECHO.finditer(plain):
        cmd = (match.group(1) or match.group(2) or "").strip().lower()
        if _move_word(cmd):
            move_at = match.start()
    if login_at > move_at:
        return ""
    return previous_move(text)


def remember(map_name: str, room: dict, block: str, save: bool = True) -> None:
    _fix["map"] = map_name
    _fix["x"] = int(room["x"])
    _fix["y"] = int(room["y"])
    _fix["room"] = block
    if map_name not in INDOOR_MAPS:
        _outdoor["map"] = map_name
        _outdoor["x"] = int(room["x"])
        _outdoor["y"] = int(room["y"])
        _outdoor["room"] = block
    if not save:
        return
    name = route_graph.identify(block) or ""
    if not name:
        parsed = room_map.room_from_block(block)
        if parsed:
            name = (parsed.get("brief") or parsed.get("street_name") or "")[:180]
    name = " ".join(name.split())[:180]
    if not name:
        return
    try:
        disc_db.ensure()
        with disc_db.connect() as con:
            cur = con.cursor()
            cur.execute("SELECT location_id FROM dbo.location WHERE name = ?", name)
            row = cur.fetchone()
            if not row:
                return
            image = f"https://dw.daftjunk.com/{map_name}.png"
            cur.execute(
                """
                MERGE dbo.location_map AS t
                USING (SELECT ? AS location_id) AS s
                ON t.location_id = s.location_id
                WHEN MATCHED THEN UPDATE SET
                    map_name = ?, x = ?, y = ?, kind = ?,
                    source_url = ?, image_url = ?, updated_at = sysdatetime()
                WHEN NOT MATCHED THEN INSERT
                    (location_id, map_name, x, y, kind, source_url, image_url)
                    VALUES (?, ?, ?, ?, ?, ?, ?);
                """,
                row[0],
                map_name,
                int(room["x"]),
                int(room["y"]),
                room.get("kind"),
                SOURCE,
                image,
                row[0],
                map_name,
                int(room["x"]),
                int(room["y"]),
                room.get("kind"),
                SOURCE,
                image,
            )
            con.commit()
    except Exception:
        return


def replay(text: str) -> None:
    """Walk recent arrivals and keep the last unique placement."""
    # Walk forward from the last named shop. A short tail can miss that shop.
    plain = hunt_loop.plain(text[-2000000:] if len(text) > 2000000 else text)
    parts = re.split(r"(?=>> ')", plain)
    pending = ""
    for part in parts:
        match = re.match(r">> '([^']+)'", part)
        if match and match.group(1).strip().lower() in STEP:
            pending = match.group(1).strip().lower()
        if "obvious exit" not in part.lower():
            continue
        map_name = city_for(part)
        mark = landmark(part)
        if mark:
            remember(mark["map"], mark, part, save=False)
            pending = ""
            continue
        shop = shop_match(map_name, part)
        if shop:
            remember(map_name, shop, part, save=False)
            pending = ""
            continue
        if pending and _fix["x"] is not None and _fix["map"] == map_name:
            nxt = snap(map_name, int(_fix["x"]), int(_fix["y"]), pending, prefer_kind(part))
            if nxt:
                remember(map_name, nxt, part, save=False)
            else:
                _fix["room"] = ""
        pending = ""


def underdock_room(block: str) -> bool:
    """True inside the Ankh underdocks. The docks road only mentions the stairs."""
    return quow_map.underdock_room(block)


def replay_underdocks(text: str) -> None:
    """Place the underdock walk from the last stair descent."""
    plain = hunt_loop.plain(text[-400000:] if len(text) > 400000 else text)
    parts = re.split(r"(?=>> ')", plain)
    pending = ""
    placed = False
    for part in parts:
        match = re.match(r">> '([^']+)'", part)
        if match:
            cmd = match.group(1).strip().lower()
            if cmd in STEP or cmd in ("down", "up"):
                pending = cmd
        if "obvious exit" not in part.lower():
            continue
        if not underdock_room(part):
            placed = False
            pending = ""
            continue
        mark = landmark(part)
        if mark and mark.get("map") == "AM_Docks":
            remember("AM_Docks", mark, part, save=False)
            placed = True
            pending = ""
            continue
        if not placed:
            low = " ".join(part.lower().split())
            if "known as the underdocks" in low and "stairway leads out" in low:
                remember(
                    "AM_Docks",
                    {"map": "AM_Docks", "x": 62, "y": 62, "kind": "circle", "name": "Underdock stairs"},
                    part,
                    save=False,
                )
                placed = True
            pending = ""
            continue
        if pending in STEP and _fix.get("map") == "AM_Docks" and _fix.get("x") is not None:
            nxt = snap("AM_Docks", int(_fix["x"]), int(_fix["y"]), pending, "circle")
            if nxt:
                remember("AM_Docks", nxt, part, save=False)
        pending = ""


def indoor_map_for(block: str) -> str:
    """Indoor map for this room, or empty when the room is outside."""
    low = " ".join(block.lower().split())
    # Score always names the guild. That line is not a Palace Guard room.
    low = re.sub(r"level \d+ in the ankh-morpork palace guard", " ", low)
    if underdock_room(block):
        return "AM_Docks"
    if "may be entered from here" in low or "stands just to the" in low:
        return ""
    # Street and gate rooms can name a nearby palace, temple, or guild.
    if hunt_loop.outdoors(block) or "land is lit" in low:
        return ""
    for map_name, hints in INDOOR_HINTS:
        if any(hint in low for hint in hints):
            return map_name
    return ""


def landmark(block: str) -> dict | None:
    """Unique rooms whose map glyph is known even when a walk has drifted."""
    low = " ".join(block.lower().split())
    # Underdock text can mention a distant bridge. Those rooms stay on AM_Docks.
    if underdock_room(block) and "worn wooden ladder leads out of the gloom" not in low and not (
        "known as the underdocks" in low
        and "stairway leads out" in low
        and "river gate" in low
        and "southwest" in low
    ):
        return None
    if (
        "known as the underdocks" in low
        and "stairway leads out" in low
        and "river gate" in low
        and "southwest" in low
    ):
        return {
            "map": "AM_Docks",
            "x": 62,
            "y": 62,
            "kind": "circle",
            "name": "Underdock stairs",
        }
    if "worn wooden ladder leads out of the gloom" in low:
        return {
            "map": "AM_Docks",
            "x": 146,
            "y": 104,
            "kind": "circle",
            "name": "Underdock ladder",
        }
    # The room minimap inserts glyphs between "down" and "to".
    if (
        "ladder leads down" in low
        and "area below the docks" in low
        and "ankh bridge" not in low
    ):
        return {
            "map": "Ankh-Morpork",
            "x": 116,
            "y": 465,
            "kind": "circle",
            "name": "Docks road ladder",
        }
    if (
        "running along the edge of the river" in low
        and "ankh bridge can be seen" in low
        and "north and east" in low
    ):
        return {
            "map": "Ankh-Morpork",
            "x": 228,
            "y": 480,
            "kind": "circle",
            "name": "Dock road south of The Soake",
        }
    if "small general store located on endless street" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 236,
            "y": 152,
            "kind": "square",
            "name": "Endless Street general store",
        }
    if "northern half of one of the most chaotic crossroads" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 452,
            "y": 200,
            "kind": "circle",
            "name": "Edgeway crossroads north",
        }
    if "this wide highway is known as edgeway road" in low and "hidden corner" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 732,
            "y": 18,
            "kind": "circle",
            "name": "Edgeway Road south of the crossroads",
        }
    if "hidden corner curves south to the west and curves south" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 746,
            "y": 32,
            "kind": "circle",
            "name": "Hidden Corner west bend",
        }
    if "hidden corner curves east to the north and curves east to the" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 718,
            "y": 18,
            "kind": "circle",
            "name": "Hidden Corner north bend",
        }
    if "park lane curves north to the northwest and curves south" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 732,
            "y": 144,
            "kind": "circle",
            "name": "Park Lane by Hide Park",
        }
    if "park lane curves northwest to the north and curves south" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 718,
            "y": 298,
            "kind": "circle",
            "name": "Park Lane north curve",
        }
    if "prouts looks much like your typical" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 648,
            "y": 410,
            "kind": "circle",
            "name": "Prouts thoroughfare",
        }
    if "traffic along prouts is quite bad" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 620,
            "y": 424,
            "kind": "circle",
            "name": "Prouts east of the junction",
        }
    if "this is the end of the soake" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 228,
            "y": 466,
            "kind": "circle",
            "name": "End of The Soake",
        }
    # Dimwell southeast of Endless is drawn on its own circles. A walk that
    # snapped onto Ankh Street leaves the marker on Batchev's map shop.
    if "deep in the well-to-do section" in low and "dimwell street" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 200,
            "y": 256,
            "kind": "circle",
            "name": "Dimwell well-to-do",
        }
    if (
        "slightly muddy path leading along the lakeside" in low
        and "intersection with water street" in low
    ):
        return {
            "map": "Ankh-Morpork",
            "x": 998,
            "y": 480,
            "kind": "circle",
            "name": "Mort Lake lakeside path",
        }
    if "just off to the southeast is the intersection of" in low and "chrononhotonthologos" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 662,
            "y": 452,
            "kind": "circle",
            "name": "Seven Sleepers west of Chrono",
        }
    if "spa lane continues to the north and curves southeast to the south" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 1068,
            "y": 256,
            "kind": "circle",
            "name": "Spa Lane north curve",
        }
    if "though fairly typical" in low and "maudlin bridge" in low and "phedre road" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 816,
            "y": 465,
            "kind": "square",
            "name": "Phedre and Chrono at Maudlin",
        }
    if "where the maul leads northeast" in low and "turnwise broadway" in low and "plaza of broken moons" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 970,
            "y": 816,
            "kind": "circle",
            "name": "Turnwise Broadway at the Maul",
        }
    if "quaint store on filigree street" in low and "north wall look out onto filigree" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 760,
            "y": 813,
            "kind": "square",
            "name": "Filigree Street quaint store",
        }
    if "queen shelox" in low and "filigree street" in low and "two shops" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 760,
            "y": 802,
            "kind": "circle",
            "name": "Filigree Street two shops",
        }
    if "phedre road" in low and "miniature clacks tower" in low and "commercial buildings" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 662,
            "y": 648,
            "kind": "circle",
            "name": "Chrono commercial curve",
        }
    if "right in the middle of dimwell street" in low and "grunefair" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 228,
            "y": 270,
            "kind": "circle",
            "name": "Dimwell, Grunefair and Ankh Street",
        }
    if "palace guard" in low and "entrance to the headquarters" in low:
        return {
            "map": "AM_Warriors",
            "x": 187,
            "y": 109,
            "kind": "circle",
            "name": "Palace Guard headquarters",
        }
    if "gate to the patrician's palace" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 942,
            "y": 858,
            "kind": "circle",
            "name": "Patrician's Palace gate",
        }
    if "west half of welcome soap" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 522,
            "y": 718,
            "kind": "circle",
            "name": "Welcome Soap west half",
        }
    if "gleam street where it intersects with cable street" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 480,
            "y": 760,
            "kind": "circle",
            "name": "Gleam Street and Cable Street",
        }
    if "end of cable street" in low and "treacle mine road" in low:
        return {
            "map": "Ankh-Morpork",
            "x": 452,
            "y": 704,
            "kind": "circle",
            "name": "Cable Street and Treacle Mine Road",
        }
    # The room minimap inserts a glyph between "bridge" and "crosses".
    if (
        "running along the edge of the river" in low
        and "crosses the river in the distance to the east" in low
    ):
        return {
            "map": "Ankh-Morpork",
            "x": 424,
            "y": 535,
            "kind": "circle",
            "name": "Dock Road west of Misbegot Bridge",
        }
    bridge = (
        ("fish dock meets up with ankh bridge", 298, 591, "Fish Dock and Ankh Bridge"),
        ("pertinent smell of the ankh river", 298, 550, "Ankh Bridge south end"),
        ("bridge bends slightly here", 298, 536, "Ankh Bridge bend"),
        ("halfway along the ankh bridge", 298, 522, "Ankh Bridge midpoint"),
        ("ankh bridge firmly spans the ankh river", 298, 508, "Ankh Bridge span"),
        ("north end of ankh bridge", 298, 494, "Ankh Bridge north end"),
        ("nonesuch street curves northeast to the east", 326, 466, "Nonesuch Street bend"),
        ("intersection of the soake", 340, 354, "Soake and Dimwell"),
        ("endless street ends abruptly", 4, 493, "Endless Street river end"),
    )
    low_exits = low
    if (
        "running along the edges of the docks" in low
        and "north, east and west" in low_exits
        and "@@@d" in low
    ):
        return {
            "map": "Ankh-Morpork",
            "x": 46,
            "y": 465,
            "kind": "circle",
            "name": "Docks junction west of the canal bridge",
        }
    # Far river-road rooms can also see Ankh Bridge. The room west of the
    # bridge is the one whose exits are north and west.
    if (
        "ankh bridge is just discernible" in low
        and "north and west" in low
        and "east and west" not in low
    ):
        return {
            "map": "Ankh-Morpork",
            "x": 298,
            "y": 480,
            "kind": "circle",
            "name": "Docks road west of Ankh Bridge",
        }
    for phrase, x, y, name in bridge:
        if phrase in low:
            return {
                "map": "Ankh-Morpork",
                "x": x,
                "y": y,
                "kind": "circle",
                "name": name,
            }
    # Street text that only says the building stands to the east is not inside.
    if "may be entered from here" in low:
        return None
    indoor = (
        ("hobliet the unnecessary", 499, 403, "Linear Tools"),
        ("linear tools", 499, 403, "Linear Tools"),
        ("emporium tea shoppe", 397, 443, "Tea Shoppe"),
        ("darryl spengler", 421, 395, "Accessories"),
        ("darren spangler", 421, 395, "Accessories"),
        ("salter rhogain", 475, 379, "Legibles"),
        ("brother strumplott", 475, 427, "Talismans"),
        ("tarnach fendertwin", 499, 379, "Consumables"),
        ("gretta shuffle", 499, 379, "Consumables"),
        ("first floor landing", 475, 403, "Emporium first floor"),
        ("ground floor hallway", 421, 419, "Emporium ground floor"),
        ("entrance hall of the magical supplies emporium", 397, 419, "Emporium entrance"),
        ("general administration office", 397, 395, "Emporium office"),
        ("rebecca palm", 445, 395, "Emporium stairs"),
    )
    for phrase, x, y, name in indoor:
        if phrase in low:
            return {
                "map": INDOOR_MAP,
                "x": x,
                "y": y,
                "kind": "square",
                "name": name,
            }
    return None


def locate(text: str) -> dict:
    """Current confirmed map position, or the last confirmed one."""
    with _LOCK:
        if _route["rooms"]:
            return dict(_fix)
        return _attach_dock_room(_locate(text), room_block(text))


def _apply_place(place: dict) -> None:
    _fix["map"] = place.get("map") or ""
    _fix["x"] = place.get("x")
    _fix["y"] = place.get("y")
    _fix["name"] = place.get("name") or ""
    _fix["room_id"] = place.get("room_id") or ""
    _fix["image"] = place.get("image") or ""


def begin_route(start_id: str, steps: list[str], key: str) -> bool:
    """Remember the rooms a speedwalk will print. No placement search."""
    if not start_id or not steps or key == _route["key"]:
        return bool(_route["rooms"])
    rooms = [start_id]
    here = start_id
    for step in steps:
        nxt = quow_map.graph_step(here, step)
        if not nxt:
            return False
        rooms.append(nxt)
        here = nxt
    _route["key"] = key
    _route["rooms"] = rooms
    _route["i"] = 0
    place = quow_map.place_of(start_id)
    if place:
        _apply_place(place)
        quow_map.hold_room(start_id)
    return True


def end_route() -> None:
    _route["key"] = ""
    _route["rooms"] = []
    _route["i"] = 0


def catch_route(printed: int, block: str = "") -> None:
    """Move the armed speedwalk to the rooms already printed."""
    if not _route["rooms"]:
        return
    _route["i"] = max(0, min(int(printed), len(_route["rooms"]) - 1))
    room_id = _route["rooms"][_route["i"]]
    place = quow_map.place_of(room_id) or {}
    if place:
        _apply_place(place)
        quow_map.hold_room(room_id, block)


# A city speedwalk prints well past 12000 characters. The alias and the
# spw echo must stay visible for the whole walk, or the map stops stepping.
SPW_WINDOW = 800000


def _spw_echo(plain: str) -> int:
    return max(plain.rfind(">> 'spw'"), plain.rfind('>> "spw"'))


_spw_cache = {"size": -1, "state": None}


def speedwalk_state(text: str) -> dict:
    """Latest spw path, rooms printed since it started, and whether it ended."""
    empty = {"key": "", "steps": [], "printed": 0, "spw_at": -1, "done": True}
    if not text:
        return empty
    size = len(text)
    cached = _spw_cache["state"]
    if cached is not None and int(_spw_cache["size"]) == size:
        return dict(cached)
    raw_spw = max(text.rfind(">> 'spw'"), text.rfind('>> "spw"'))
    # An old speedwalk is finished. Plain of the last 800,000 characters on
    # every map refresh held the spectator for about a tenth of a second.
    if raw_spw < 0 or size - raw_spw > SPW_WINDOW:
        _spw_cache["size"] = size
        _spw_cache["state"] = empty
        return dict(empty)
    start = max(0, raw_spw - 12000)
    plain = hunt_loop.plain(text[start:])
    spw_at = _spw_echo(plain)
    if spw_at < 0:
        _spw_cache["size"] = size
        _spw_cache["state"] = empty
        return dict(empty)
    before = plain[:spw_at]
    at = before.lower().rfind("alias spw ")
    if at < 0:
        _spw_cache["size"] = size
        _spw_cache["state"] = empty
        return dict(empty)
    line = plain[at:].splitlines()[0]
    body = line.split("alias spw ", 1)[-1].strip().strip("'\"")
    steps = [step.strip().strip("'\"") for step in body.split(";") if step.strip().strip("'\"")]
    if not steps:
        _spw_cache["size"] = size
        _spw_cache["state"] = empty
        return dict(empty)
    rest = plain[spw_at:]
    printed = rest.lower().count("obvious exit")
    done = printed >= len(steps)
    later = rest.find(">> ", 3)
    last_exit = rest.lower().rfind("obvious exit")
    if later > 0 and (last_exit < 0 or later > last_exit):
        done = True
    state = {
        "key": body,
        "steps": steps,
        "printed": printed,
        "spw_at": raw_spw,
        "done": done,
    }
    _spw_cache["size"] = size
    _spw_cache["state"] = state
    return dict(state)


def planned_speedwalk(text: str) -> tuple[str, list[str]]:
    """Latest unfinished spw path, or empty once that walk has ended."""
    state = speedwalk_state(text)
    if state["done"] or not state["steps"]:
        return "", []
    return state["key"], state["steps"]


def _attach_dock_room(fix: dict, block: str) -> dict:
    """Give an underdock coordinate its Quow room when the walk already placed it."""
    if fix.get("room_id") or not block or fix.get("x") is None:
        return fix
    if (fix.get("map") or "") not in ("AM_Docks", "AM Docks"):
        return fix
    room_id = quow_map.room_on_pixel(5, int(fix["x"]), int(fix["y"]), block)
    placed = quow_map.place_of(room_id) if room_id else None
    if not placed:
        return fix
    fix["room_id"] = room_id
    fix["name"] = placed.get("name") or fix.get("name") or ""
    fix["image"] = placed.get("image") or fix.get("image") or ""
    _fix["room_id"] = room_id
    _fix["name"] = fix["name"]
    _fix["image"] = fix["image"]
    return fix


def _locate(text: str) -> dict:
    block = room_block(text)
    if not block:
        return dict(_fix)
    placed = quow_map.locate(text, block, lambda _text: arrival_command(block, text))
    # Underdock looks were matching the city docks road. Those rooms belong
    # on the AM Docks map, not on the Ankh-Morpork street crop.
    if placed and underdock_room(block) and placed.get("map_id") != 5:
        placed = None
    # An outdoor look is not the temple or courtyard the marker got stuck on.
    # The Palace Guard courtyard prints the weather and still belongs on AM Warriors.
    if placed and hunt_loop.outdoors(block) and int(placed.get("map_id") or 0) not in quow_map.OUTDOOR_MAPS:
        if not quow_map.exits_equal(placed.get("room_id") or "", block):
            placed = None
    if not placed and indoor_fix() and hunt_loop.outdoors(block) and not indoor_map_for(block):
        quow_map._here["room_id"] = ""
        quow_map._here["block"] = ""
        quow_map._here["move"] = ""
        quow_map._miss_key = ""
        quow_map._replay_at = 0
        placed = quow_map.locate(text, block, lambda _text: arrival_command(block, text))
        if placed and hunt_loop.outdoors(block) and int(placed.get("map_id") or 0) not in quow_map.OUTDOOR_MAPS:
            if not quow_map.exits_equal(placed.get("room_id") or "", block):
                placed = None
    if placed:
        _fix["map"] = placed["map"]
        _fix["x"] = int(placed["x"])
        _fix["y"] = int(placed["y"])
        _fix["room"] = block
        _fix["image"] = placed["image"]
        _fix["name"] = placed.get("name") or ""
        _fix["room_id"] = placed.get("room_id") or ""
        if placed["map_id"] in quow_map.OUTDOOR_MAPS:
            _outdoor["map"] = placed["map"]
            _outdoor["x"] = int(placed["x"])
            _outdoor["y"] = int(placed["y"])
            _outdoor["room"] = block
            _outdoor["image"] = placed["image"]
        return dict(_fix)
    # Quow has the room graph for every mapped area. A glyph snap can land on
    # the wrong street, so an unmatched room keeps the last confirmed Quow fix.
    # A room that names another city must not keep the previous city's marker.
    named = quow_map.named_city_map(block)
    kept = quow_map._rooms.get(_fix.get("room_id") or "")
    if named and kept and kept["map_id"] in quow_map.OUTDOOR_MAPS and kept["map_id"] != named:
        _fix["map"] = quow_map.map_name(named)
        _fix["x"] = None
        _fix["y"] = None
        _fix["room"] = block
        _fix["image"] = str(quow_map.image_path(named))
        _fix["name"] = ""
        _fix["room_id"] = ""
        return dict(_fix)
    # An outdoor look must not keep an indoor marker. Quow can miss the
    # street after a bad indoor follow, and the last temple or courtyard
    # fix would otherwise stay on the minimap.
    kept_indoor = indoor_fix()
    if kept_indoor and hunt_loop.outdoors(block) and not indoor_map_for(block):
        _fix["map"] = ""
        _fix["x"] = None
        _fix["y"] = None
        _fix["room"] = ""
        _fix["room_id"] = ""
        _fix["image"] = ""
        _fix["name"] = ""
    elif _fix.get("room_id") or _fix.get("image"):
        # Keep the last room only while this look still confirms it. After a
        # move, a guessed street snap would show the wrong circle.
        kept_id = _fix.get("room_id") or quow_map._here.get("room_id") or ""
        moved = arrival_command(block, text)
        left = bool(moved and quow_map.room_step(moved) and block != _fix.get("room"))
        if kept_id and quow_map.arrival_confirms(kept_id, block) and not left:
            return dict(_fix)
        _fix["map"] = ""
        _fix["x"] = None
        _fix["y"] = None
        _fix["room"] = ""
        _fix["room_id"] = ""
        _fix["image"] = ""
        _fix["name"] = ""
        mark = landmark(block)
        if mark:
            remember(mark["map"], mark, block)
            return dict(_fix)
        return dict(_fix)
    mark = landmark(block)
    if mark:
        remember(mark["map"], mark, block)
        return dict(_fix)
    indoor = indoor_map_for(block)
    if indoor:
        if indoor == "AM_Docks":
            replay_underdocks(text)
            if _fix.get("map") == "AM_Docks" and _fix.get("x") is not None:
                return dict(_fix)
        if _fix.get("map") != indoor:
            _fix["map"] = indoor
            _fix["x"] = None
            _fix["y"] = None
            _fix["room"] = block
        elif block != _fix.get("room") and _fix.get("x") is not None:
            direction = last_direction(text)
            if direction:
                nxt = snap(indoor, int(_fix["x"]), int(_fix["y"]), direction, prefer_kind(block))
                if nxt:
                    remember(indoor, nxt, block)
                    return dict(_fix)
            _fix["room"] = block
        else:
            _fix["room"] = block
        return dict(_fix)
    if _fix.get("map") in INDOOR_MAPS:
        # Back outside: resume the last city fix, then follow the exit step.
        if _outdoor.get("x") is not None:
            _fix.update(_outdoor)
        else:
            _fix["map"] = ""
            _fix["x"] = None
            _fix["y"] = None
            _fix["room"] = ""
    if block == _fix["room"] and _fix["x"] is not None:
        return dict(_fix)
    if _fix["x"] is None or _fix.get("map") in INDOOR_MAPS:
        replay(text)
        if _fix.get("map") in INDOOR_MAPS and not indoor_map_for(block):
            if _outdoor.get("x") is not None:
                _fix.update(_outdoor)
            else:
                _fix["map"] = ""
                _fix["x"] = None
                _fix["y"] = None
                _fix["room"] = ""
        if _fix["x"] is not None and room_block(text) == _fix["room"]:
            return dict(_fix)
    map_name = city_for(block)
    shop = shop_match(map_name, block)
    if shop:
        remember(map_name, shop, block)
        return dict(_fix)
    direction = last_direction(text)
    if _fix["x"] is not None and _fix["map"] == map_name and direction:
        nxt = snap(map_name, int(_fix["x"]), int(_fix["y"]), direction, prefer_kind(block))
        if nxt and _snap_fits(nxt, block):
            remember(map_name, nxt, block)
            return dict(_fix)
    if not _fix["map"]:
        _fix["map"] = map_name
    return dict(_fix)


_IMAGE_CACHE = {}


def _crop_image(fix: dict):
    map_name = fix.get("map") or "Ankh-Morpork"
    image_path = fix.get("image") or ""
    if not image_path or not Path(image_path).exists():
        daftjunk_rooms.ensure_files()
        image_path = daftjunk_rooms.map_path(map_name)
        if map_name in INDOOR_MAPS and not Path(image_path).exists():
            image_path = str(ROOT / "daftjunk" / (map_name + ".png"))
    cached = _IMAGE_CACHE.get(image_path)
    if cached is None:
        cached = Image.open(image_path).convert("RGB")
        _IMAGE_CACHE[image_path] = cached
    return cached


def _snap_fits(room: dict, block: str) -> bool:
    """False when the snapped pixel is a Quow room whose exits disagree."""
    if room.get("x") is None or not block or not quow_map.printed_exits(block):
        return True
    map_id = 1
    pixel = quow_map.room_on_pixel(map_id, int(room["x"]), int(room["y"]), block)
    if not pixel:
        return True
    return quow_map.exits_agree(pixel, block) and quow_map.street_fits(pixel, block)


def crop_mark(text: str) -> dict | None:
    """Pixel of the confirmed coordinate inside the 126px minimap crop."""
    fix = locate(text)
    if fix.get("x") is None or fix.get("y") is None:
        return None
    image = _crop_image(fix)
    x, y = int(fix["x"]), int(fix["y"])
    half = CROP // 2
    left = max(0, min(image.size[0] - CROP, x - half))
    top = max(0, min(image.size[1] - CROP, y - half))
    return {"x": x - left, "y": y - top}


def parse_stamp(stamp: str) -> tuple[str, int, int] | None:
    """Map name and pixel from a stamp such as Ankh-Morpork:289:986."""
    text = str(stamp or "").strip()
    if text.count(":") < 2:
        return None
    map_name, x_text, y_text = text.rsplit(":", 2)
    if not map_name or not x_text.lstrip("-").isdigit() or not y_text.lstrip("-").isdigit():
        return None
    return map_name, int(x_text), int(y_text)


def _image_for_map(map_name: str, fix: dict):
    if (fix.get("map") or "") == map_name and fix.get("image"):
        return _crop_image(fix)
    for map_id, (label, _filename) in quow_map.MAPS.items():
        if label == map_name:
            path = quow_map.image_path(map_id)
            if path.exists():
                cached = _IMAGE_CACHE.get(str(path))
                if cached is None:
                    cached = Image.open(path).convert("RGB")
                    _IMAGE_CACHE[str(path)] = cached
                return cached
    return _crop_image({"map": map_name, "image": ""})


def _crop_bytes(image, x, y) -> bytes:
    if x is None or y is None:
        x, y = image.size[0] // 2, image.size[1] // 2
    half = CROP // 2
    left = max(0, min(image.size[0] - CROP, int(x) - half))
    top = max(0, min(image.size[1] - CROP, int(y) - half))
    crop = image.crop((left, top, left + CROP, top + CROP))
    buf = io.BytesIO()
    crop.save(buf, format="PNG")
    return buf.getvalue()


def crop_png(text: str) -> bytes:
    """126px crop centred on the confirmed coordinate. The page draws the marker."""
    global _crop_key, _crop_png
    fix = locate(text)
    map_name = fix.get("map") or "Ankh-Morpork"
    x, y = fix.get("x"), fix.get("y")
    key = (map_name, x, y, fix.get("image") or "")
    if key == _crop_key and _crop_png:
        return _crop_png
    image = _crop_image(fix)
    _crop_key = key
    _crop_png = _crop_bytes(image, x, y)
    return _crop_png


def crop_stamp(text: str, stamp: str) -> bytes:
    """Crop the coordinate named by a map-path stamp, or the current room."""
    parsed = parse_stamp(stamp)
    if not parsed:
        return crop_png(text)
    map_name, x, y = parsed
    # The stamp already names the map and pixel. Locating the live room again
    # made /minimap.png take longer than the stall check's timeout.
    image = _image_for_map(map_name, {"map": map_name, "image": ""})
    return _crop_bytes(image, x, y)


def stamp(text: str) -> str:
    fix = locate(text)
    return f"{fix.get('map')}:{fix.get('x')}:{fix.get('y')}"


_advance_at = -1


def _room_ends(text: str, start: int) -> list[tuple[int, bool]]:
    """Raw indexes just after each newly completed room, skipping look-through."""
    ends = []
    pos = max(0, start)
    # Only the new tail is searched. Lowercasing the whole console made each
    # speedwalk room wait on a multi-megabyte scan.
    window_at = max(0, pos - 40)
    low = text[window_at:].lower()
    while True:
        found = low.find("obvious exit", max(0, pos - window_at))
        if found < 0:
            break
        at = window_at + found
        stop = text.find(".", at)
        if stop < 0:
            break
        plain = hunt_loop.plain(text[max(0, at - 4000) : stop + 1])
        exit_at = plain.lower().rfind("obvious exit")
        cmd = _echo_command(plain, exit_at) if exit_at >= 0 else ""
        ends.append((stop + 1, _look_through(cmd)))
        pos = stop + 1
    return ends


def advance(text: str) -> list[dict]:
    """Place every room printed since the last call, oldest first."""
    global _advance_at
    if not text:
        return []
    if _advance_at < 0 or len(text) < _advance_at:
        locate(text)
        _advance_at = len(text)
        return []
    if len(text) == _advance_at:
        return []
    # A replay can print hundreds of rooms before the next view. Locating
    # each one holds the spectator log until that walk finishes.
    # A speedwalk already knows the rooms, so a backlog still steps them.
    if len(text) - _advance_at > 80000 and not _route["rooms"]:
        locate(text)
        _advance_at = len(text)
        return []
    steps = []
    last = f"{_fix.get('map')}:{_fix.get('x')}:{_fix.get('y')}#{_fix.get('room_id') or ''}"
    for end, skipped in _room_ends(text, _advance_at):
        _advance_at = end
        if skipped:
            continue
        prefix = text[:end]
        if _route["rooms"]:
            if _route["i"] + 1 < len(_route["rooms"]):
                _route["i"] += 1
            room_id = _route["rooms"][_route["i"]]
            placed = quow_map.place_of(room_id) or {}
            _apply_place(placed)
            quow_map.hold_room(room_id, room_block(prefix))
            fix = dict(_fix)
            place = f"{_fix.get('map')}:{_fix.get('x')}:{_fix.get('y')}"
        else:
            fix = locate(prefix)
            place = stamp(prefix)
        room_id = fix.get("room_id") or ""
        step_key = place + "#" + room_id
        if step_key == last or place.endswith(":None:None"):
            continue
        steps.append({
            "stamp": place,
            "room_id": room_id,
            "mark": crop_mark(prefix),
            "street": (fix.get("name") or "").strip(),
            "map": fix.get("map") or "",
            "x": fix.get("x"),
            "y": fix.get("y"),
        })
        last = step_key
    # Keep the cursor behind an unfinished exits sentence.
    tail = text[_advance_at:]
    if "obvious exit" not in tail.lower():
        _advance_at = len(text)
    return steps
