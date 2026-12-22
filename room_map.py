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
            "cellar",
            "stout iron bars",
            "candelabra",
        )
    ):
        return "Pseudopolis Yard Watch House"
    if hits:
        return hits[0][:120]
    return ""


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
                        brief = COALESCE(NULLIF(brief, ''), ?)
                    WHERE room_map_id = ?
                    """,
                    room["street_name"] or None,
                    room["brief"] or None,
                    row[0],
                )
                updated += 1
            else:
                cur.execute(
                    """
                    INSERT INTO dbo.room_map
                        (fingerprint, street_name, minimap, exits, brief)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    room["fingerprint"],
                    room["street_name"] or None,
                    room["minimap"],
                    room["exits"] or None,
                    room["brief"] or None,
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
            if cur.fetchone():
                continue
            cur.execute(
                """
                INSERT INTO dbo.room_map
                    (fingerprint, street_name, minimap, exits, brief)
                VALUES (?, ?, ?, ?, ?)
                """,
                room["fingerprint"],
                room["street_name"] or None,
                room["minimap"],
                room["exits"] or None,
                room["brief"] or None,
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
        text = path.read_text(encoding="utf-8", errors="replace")
        if len(text) < self.consumed:
            self.consumed = 0
            self.carry = ""
            self.street = ""
        chunk = text[self.consumed :]
        buf = self.carry + chunk
        parts = re.split(r"(?m)^>> ", buf)
        self.carry = parts[-1]
        self.consumed = len(text)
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
