"""Save each room's mini map and street name for later reorientation.

Reads play-console text only. Does not send Discworld commands.
"""
import hashlib
import re
from pathlib import Path

import disc_db

ROOT = Path(__file__).resolve().parent
CONSOLE = ROOT / "play-console.txt"
TOKEN = re.compile(r"\x1b\[([0-9;]*)m|\x1b\[([0-9;]*[A-Za-z])")
MAP_GLYPHS = set("*$@&+#%|^-=/\\xX")
PLACE = re.compile(
    r"\b((?:The )?(?:Street of [A-Z][A-Za-z'’-]+(?: [A-Z][A-Za-z'’-]+){0,3}"
    r"|[A-Z][A-Za-z'’-]+(?: [A-Z][A-Za-z'’-]+){0,4} "
    r"(?:Street|Place|Road|Lane|Way|Avenue|Bridge|Gate|Yard|Alley|Parade|"
    r"Square|Broadway|Hill|Market|Row|Terrace|Walk|Circus|Close)))\b"
)
STREETISH = re.compile(
    r"^(?:Street of .+|.+\b(?:Street|Place|Road|Lane|Way|Avenue|Bridge|Yard|Alley|Parade|"
    r"Square|Broadway|Hill|Market|Row|Terrace|Walk|Circus|Close))$"
)
CORNER = re.compile(
    r"\bcorner of ([A-Z][A-Za-z'’ -]+?) and ([A-Z][A-Za-z'’ -]+?)(?:[.,]|$)"
)


def plain(text: str) -> str:
    text = TOKEN.sub("", text).replace("\r", "")
    return re.sub(r"(?:\d{1,3};)+\d{1,3}m", "", text)


def desc_start(line: str) -> int | None:
    for i, ch in enumerate(line):
        if ch.isalpha() and ch not in MAP_GLYPHS:
            return i
    return None


def map_prefix(line: str) -> str | None:
    start = desc_start(line)
    prefix = line if start is None else line[:start]
    if not any(ch in MAP_GLYPHS for ch in prefix):
        return None
    if any(ch not in MAP_GLYPHS and ch != " " for ch in prefix):
        return None
    return prefix.rstrip()


def street_name(brief: str) -> str:
    corner = CORNER.search(brief)
    if corner:
        return f"{corner.group(1).strip()} and {corner.group(2).strip()}"[:120]
    hits = []
    for hit in PLACE.finditer(brief):
        name = hit.group(1).strip()
        if name.lower().startswith("the "):
            name = name[4:]
        hits.append(name)
    streetish = [
        name
        for name in hits
        if name.lower().startswith("street of ") or STREETISH.search(name)
    ]
    here = re.compile(
        r"(?:this is (?:a part of |the |part of )?|part of |)"
        r"({name})\b(?: which)? (?:continues|runs|curves|leads|stretches)",
        re.I,
    )
    for name in streetish:
        if here.pattern and re.search(
            here.pattern.format(name=re.escape(name)), brief, re.I
        ):
            return name[:120]
        if re.search(rf"\bthis is (?:a part of |the |part of )?{re.escape(name)}\b", brief, re.I):
            return name[:120]
        if re.search(rf"\bpart of (?:the )?{re.escape(name)}\b", brief, re.I):
            return name[:120]
        if re.search(rf"\b(?:beginning|end)[^.]*\bof (?:the )?{re.escape(name)}\b", brief, re.I):
            return name[:120]
        if re.search(rf"\b{re.escape(name)}\b is\b", brief, re.I):
            return name[:120]
    for name in streetish:
        return name[:120]
    low = brief.lower()
    if any(
        phrase in low
        for phrase in (
            "watch house",
            "watch's training",
            "stout iron bars",
            "candelabra",
        )
    ):
        return "Pseudopolis Yard Watch House"
    if hits:
        return hits[0][:120]
    return ""


WAY = re.compile(
    r"\b(street|road|lane|avenue|alley|bridge|walk|way|row|yard|place|"
    r"plaza|square|broadway|parade|gate|hill|terrace|circus|close|"
    r"collar|path|junction|maul|cham|soake|prouts|ridings|willows)\b",
    re.I,
)
INTERIOR = (
    "rather blue store",
    "there is a bed here",
    "a crib",
    "bedroom",
    "inside the stall",
    "you are inside",
    "iron-lined vault",
    "iron-lined room",
    "shop counter",
    "tellers",
    "this bank is the only",
    "main bar of",
    "mended drum",
    "high altar",
    "rows of pews",
    "entrance hall of the magical",
    "ground floor hallway",
    "first floor landing",
    "main desk",
    "corridor",
    "cellar",
    "candelabra",
    "prison cell",
    "training ground",
    "guild library",
    "smithy",
    "renovated warehouse",
    "tables of various kinds",
    "grave's hope",
    "bones and rotting flesh",
    "commercial property",
    "general store",
    "general shop",
    "second-hand shop",
    "second hand shop",
    "weapon and armour shop",
    "this shop",
    "this is a shop",
    "friendly-looking shop",
    "run-down old shop",
    "toga shop",
    "linear tools shop",
    "home, and shop",
    "obviously the shop",
    "martial aids shop",
    "auriental exotica section",
    "polished wooden counter",
    "shiny counter",
    "shop catering",
    "displayed on racks",
    "this shop has seen",
    "clean, airy room",
    "high counter",
    "overlooking the street",
    "centre of the room",
    "shops on this floor",
    "spiral staircase",
    "pour down the slide",
)
SHOP_INTERIOR = tuple(
    mark
    for mark in INTERIOR
    if "shop" in mark or "store" in mark or "counter" in mark
)


def _market_room(low: str, named: str) -> bool:
    """True in a market. A street that only mentions a market stays a street."""
    if named.endswith(" market"):
        return not re.search(r"\b(street|road|lane|avenue|walk|row)\b", low)
    if re.search(r"\b(?:royal|job|harbour|sator) market\b", low):
        return not re.search(r"\b(street|road|lane|avenue|walk|row)\b", low)
    return False


def _interior_room(low: str) -> bool:
    if not low:
        return False
    outside_shop = bool(
        re.search(r"\boutside (?:of )?(?:a |the |an )", low) or "you are outside" in low
    )
    if outside_shop and not any(
        mark in low
        for mark in (
            "there is a bed here",
            "bedroom",
            "iron-lined vault",
            "mended drum",
            "corridor",
            "cellar",
        )
    ):
        return any(mark in low for mark in INTERIOR if mark not in SHOP_INTERIOR)
    return any(mark in low for mark in INTERIOR)


def is_street_room(brief: str, exits: str = "", street: str = "", store: bool = False) -> bool:
    """True when the room itself is a street or other public way."""
    if store:
        return False
    text = " ".join((brief or "").split())
    low = text.lower()
    named = (street or "").strip().lower()
    exit_text = " ".join((exits or "").lower().split())
    if exit_text == "backward":
        return False
    if "watch house" in named:
        return False
    if _interior_room(low) or _market_room(low, named):
        return False
    if not low:
        return bool(named and WAY.search(named) and not named.endswith(" market"))
    import hunt_loop

    sample = text + "\nThere are obvious exits: " + (exits or "out") + "."
    if hunt_loop.on_street(sample):
        return True
    if WAY.search(low):
        return True
    if named and WAY.search(named) and not named.endswith(" market"):
        return True
    if re.search(r"\bthis road\b", low):
        return True
    return False


def fingerprint(street: str, minimap: str, exits: str) -> str:
    blob = f"{street}\n{minimap}\n{exits}".encode("utf-8")
    return hashlib.sha1(blob).hexdigest()


def room_from_block(block: str) -> dict | None:
    lines = [plain(line) for line in block.splitlines()]
    if lines and lines[0].endswith("'"):
        lines = lines[1:]
    lines = [line for line in lines if not line.lower().startswith("queued command:")]
    exit_at = None
    for i, line in enumerate(lines):
        if "obvious exit" in line.lower():
            exit_at = i
            break
    if exit_at is None:
        return None
    prefixes = []
    desc = []
    saw_at = False
    for line in lines[:exit_at]:
        prefix = map_prefix(line)
        if prefix is None:
            if desc or line.strip():
                # Description can continue on a line with no map glyphs.
                text = line.strip()
                if text and not text.startswith(">>") and not text.startswith(">"):
                    desc.append(text)
            continue
        prefixes.append(prefix)
        if "@" in prefix:
            saw_at = True
        start = desc_start(line)
        if start is not None:
            desc.append(line[start:].strip())
    if not saw_at or not prefixes:
        return None
    brief = " ".join(desc)
    brief = " ".join(brief.split())
    # Drop weather and crowd footer sentences from the street scan source,
    # but keep the opening description.
    brief = brief.split("One or two people")[0].split("It is a ")[0].strip()
    exits_line = " ".join(lines[exit_at].split())
    follow = exit_at + 1
    while "." not in exits_line and follow < len(lines):
        nxt = lines[follow].strip()
        if not nxt or nxt.startswith(">>") or nxt.startswith(">"):
            break
        start = desc_start(lines[follow])
        piece = lines[follow][start:].strip() if start is not None else nxt
        if not piece:
            break
        exits_line = exits_line + " " + piece
        follow += 1
    exits_line = " ".join(exits_line.split())
    exits = exits_line.split(":", 1)[-1].strip().rstrip(".")
    street = street_name(brief)
    minimap = "\n".join(prefixes)
    return {
        "street_name": street,
        "minimap": minimap,
        "exits": exits[:200],
        "brief": brief[:240],
        "fingerprint": fingerprint(street, minimap, exits),
    }


def rooms_in(text: str) -> list[dict]:
    parts = re.split(r"(?m)^>> ", text)
    found = []
    seen = set()
    street = ""
    for part in parts:
        room = room_from_block(part)
        if not room:
            continue
        named = room["street_name"]
        if named and (
            STREETISH.search(named)
            or named.lower().startswith("street of ")
            or named == "Pseudopolis Yard Watch House"
        ):
            street = named
        elif street:
            # A gate mention is not the street underfoot.
            room["street_name"] = street
            room["fingerprint"] = fingerprint(street, room["minimap"], room["exits"])
        elif named:
            street = named
        if room["fingerprint"] in seen:
            continue
        seen.add(room["fingerprint"])
        found.append(room)
    return found


def save_rooms(rooms: list[dict]) -> tuple[int, int]:
    disc_db.ensure()
    inserted = 0
    updated = 0
    with disc_db.connect() as con:
        cur = con.cursor()
        for room in rooms:
            cur.execute(
                "SELECT room_map_id FROM dbo.room_map WHERE fingerprint = ?",
                room["fingerprint"],
            )
            row = cur.fetchone()
            if row:
                cur.execute(
                    """
                    UPDATE dbo.room_map
                    SET updated_at = sysdatetime(),
                        street_name = COALESCE(NULLIF(street_name, ''), ?),
                        brief = COALESCE(NULLIF(brief, ''), ?),
                        is_street = ?
                    WHERE room_map_id = ?
                    """,
                    room["street_name"] or None,
                    room["brief"] or None,
                    1 if is_street_room(room.get("brief") or "", room.get("exits") or "", room.get("street_name") or "") else 0,
                    row[0],
                )
                updated += 1
            else:
                cur.execute(
                    """
                    INSERT INTO dbo.room_map
                        (fingerprint, street_name, minimap, exits, brief, is_street)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    room["fingerprint"],
                    room["street_name"] or None,
                    room["minimap"],
                    room["exits"] or None,
                    room["brief"] or None,
                    1 if is_street_room(room.get("brief") or "", room.get("exits") or "", room.get("street_name") or "") else 0,
                )
                inserted += 1
        con.commit()
    return inserted, updated


def known_fingerprints() -> set[str]:
    disc_db.ensure()
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute("SELECT fingerprint FROM dbo.room_map")
        return {row[0] for row in cur.fetchall() if row[0]}


def insert_rooms(rooms: list[dict]) -> int:
    """Insert rooms that are not already saved. Existing rows stay unchanged."""
    if not rooms:
        return 0
    disc_db.ensure()
    inserted = 0
    with disc_db.connect() as con:
        cur = con.cursor()
        for room in rooms:
            cur.execute(
                "SELECT room_map_id FROM dbo.room_map WHERE fingerprint = ?",
                room["fingerprint"],
            )
            row = cur.fetchone()
            flag = 1 if is_street_room(
                room.get("brief") or "",
                room.get("exits") or "",
                room.get("street_name") or "",
            ) else 0
            if row:
                cur.execute(
                    "UPDATE dbo.room_map SET is_street = ? WHERE room_map_id = ?",
                    flag,
                    row[0],
                )
                continue
            cur.execute(
                """
                INSERT INTO dbo.room_map
                    (fingerprint, street_name, minimap, exits, brief, is_street)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                room["fingerprint"],
                room["street_name"] or None,
                room["minimap"],
                room["exits"] or None,
                room["brief"] or None,
                flag,
            )
            inserted += 1
        con.commit()
    return inserted


class HarvestState:
    """Parse only console text added since the previous harvest."""

    def __init__(self) -> None:
        self.consumed = 0
        self.carry = ""
        self.street = ""
        self.seen = known_fingerprints()

    def poll(self, path: Path = CONSOLE) -> tuple[int, int]:
        size = path.stat().st_size if path.exists() else 0
        if size < self.consumed:
            self.consumed = 0
            self.carry = ""
            self.street = ""
        if size == self.consumed:
            return 0, 0
        with path.open("rb") as handle:
            handle.seek(self.consumed)
            chunk = handle.read().decode("utf-8", errors="replace")
        self.consumed = size
        buf = self.carry + chunk
        parts = re.split(r"(?m)^>> ", buf)
        self.carry = parts[-1]
        ready = list(parts[:-1])
        if "obvious exit" in self.carry.lower():
            ready.append(self.carry)
        fresh = []
        for part in ready:
            room = room_from_block(part)
            if not room:
                continue
            named = room["street_name"]
            if named and (
                STREETISH.search(named)
                or named.lower().startswith("street of ")
                or named == "Pseudopolis Yard Watch House"
            ):
                self.street = named
            elif self.street:
                room["street_name"] = self.street
                room["fingerprint"] = fingerprint(self.street, room["minimap"], room["exits"])
            elif named:
                self.street = named
            if room["fingerprint"] in self.seen:
                continue
            self.seen.add(room["fingerprint"])
            fresh.append(room)
        inserted = insert_rooms(fresh)
        return len(fresh), inserted


def harvest(path: Path = CONSOLE) -> tuple[int, int, int]:
    text = path.read_text(encoding="utf-8", errors="replace")
    rooms = rooms_in(text)
    inserted = insert_rooms(rooms)
    return len(rooms), inserted, 0
