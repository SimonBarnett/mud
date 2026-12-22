"""Record area-hunt locations and find a route to a general store.

A room is identified by its street and mini map. Printed exits stay with
that key because two Filigree rooms can share a street and a map.
Creature marks on the map are ignored, so the same room keeps one key.
"""
import hashlib
import re
from collections import deque
from pathlib import Path

import hunt_loop as h
import room_map
import route_graph
import disc_db

CONSOLE = Path(r"C:\mud\play-console.txt")

DIRS = (
    "north", "northeast", "east", "southeast", "south", "southwest",
    "west", "northwest", "up", "down", "backward", "out", "in",
)
BACK = {
    "north": "south", "south": "north", "east": "west", "west": "east",
    "northeast": "southwest", "southwest": "northeast",
    "northwest": "southeast", "southeast": "northwest",
    "up": "down", "down": "up",
}

STORE_MARKS = (
    "quaint store on filigree street",
    "j. r. hartley, proprietor of this general store",
    "this is a general shop on elm street",
    "mrs green's second-hand shop",
    "holbrook's general store",
    "ming lane general store",
    "rickety wooden shack does a small business in second-hand",
    "manny's useful things",
    "manny usefull",
)


def norm(text: str) -> str:
    return " ".join((text or "").lower().split())


def clean_brief(brief: str) -> str:
    """Drop speech that the room parser sometimes keeps in front of the description."""
    parts = re.split(r"(?<=[.!?])\s+", " ".join(brief.split()))
    transient = re.compile(
        r"\b(?:says|asks|exclaims|shouts|whispers|yells|shakes|wanders|checks|"
        r"arrives|leaves|walks|singing|scratches)\b",
        re.I,
    )
    kept = [part for part in parts if not transient.search(part)]
    # A transient sentence at the front should not become part of the room name.
    while kept and len(kept) > 1 and not re.search(
        r"\b(?:this is|street|road|way|bridge|parade|collar|square|plaza|store|shop|here)\b",
        kept[0],
        re.I,
    ):
        kept.pop(0)
    text = " ".join(kept).strip() or " ".join(brief.split())
    return text[:180]


def room_from_text(text: str):
    plain = h.plain(text)
    parts = re.split(r"(?m)^>> ", plain)
    for part in reversed(parts):
        parsed = room_map.room_from_block(part)
        if parsed:
            return parsed
    parsed = room_map.room_from_block(plain)
    return parsed


_CREATURE = re.compile(r"[*$@&+%xX]")
_STREET_IN_BRIEF = re.compile(
    r"\b(Gods' Collar|Pigsty Hill|Filigree Street|Elm Street|Cheap Street|"
    r"Holofernes Street|Pleaders Row|Lower Broadway|Peasant Parade)\b",
    re.I,
)


def stable_map(minimap: str) -> str:
    lines = [_CREATURE.sub("#", line).rstrip() for line in (minimap or "").splitlines()]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines)


def street_name(room, carried: str = "") -> str:
    named = (room.get("street_name") or "").strip()
    if named:
        return named
    hit = _STREET_IN_BRIEF.search(room.get("brief") or "")
    if hit:
        return hit.group(1)
    return carried


def room_key(room) -> tuple[str, str, str]:
    """Street, stable mini map, and printed exits."""
    street = street_name(room, room.get("carried_street") or "")
    exits = re.sub(r"\d+m", "", norm(room.get("exits") or "")).rstrip(".")
    return (norm(street), stable_map(room.get("minimap") or ""), exits)


def place_key(key) -> str:
    blob = f"{key[0]}\n{key[1]}\n{key[2]}".encode("utf-8")
    return hashlib.sha1(blob).hexdigest()


def is_store(room) -> bool:
    """True for a general store. A street key is looked up in the database."""
    if isinstance(room, tuple):
        ensure_places()
        with disc_db.connect() as con:
            cur = con.cursor()
            cur.execute("SELECT is_store FROM dbo.place WHERE place_key = ?", place_key(room))
            row = cur.fetchone()
            return bool(row and row[0])
    brief = norm(room.get("brief") or "")
    exits = norm(room.get("exits") or "")
    text = norm(room.get("text") or brief)
    if "outside" in brief:
        return False
    if "quaint store on filigree street" in brief and exits == "north":
        return True
    if "general shop on elm street" in brief and exits == "south":
        return True
    if "j. r. hartley" in brief and exits == "south":
        return True
    # The shop brief is cut before Pigsty Hill, and Holbrook is named after the exits.
    if exits == "west" and "pigsty hill" in text and "holbrook" in text and "outside" not in brief:
        return True
    if "mrs green" in text and ("second-hand" in brief or "second hand" in brief):
        return True
    return any(mark in brief for mark in STORE_MARKS)


_previous = {"key": None, "name": ""}


def location_name(room) -> str:
    return clean_brief(room["brief"])


def exits_dict(room) -> dict:
    raw = norm(room["exits"]).replace(" and ", ", ")
    found = {}
    for part in raw.split(","):
        part = re.sub(r"[^a-z ]", "", part).strip()
        if part:
            found[part] = ""
    return found


def touch(name: str) -> None:
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute(
            "UPDATE dbo.location SET updated_at = sysdatetime() WHERE name = ?",
            name[:180],
        )
        con.commit()


def ensure_places() -> None:
    disc_db.ensure()


def save_place(room, text: str = "") -> tuple[str, str, str]:
    """Save one room under its street and map. Returns the room key."""
    ensure_places()
    key = room_key(room)
    store = is_store({**room, "text": text or room.get("brief") or ""})
    brief = clean_brief(room.get("brief") or "")[:240]
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute("SELECT place_id, is_store FROM dbo.place WHERE place_key = ?", place_key(key))
        row = cur.fetchone()
        if row:
            cur.execute(
                """
                UPDATE dbo.place
                SET brief = COALESCE(NULLIF(brief, ''), ?),
                    is_store = CASE WHEN ? = 1 THEN 1 ELSE is_store END,
                    notes = CASE WHEN ? = 1 THEN 'General store. Sell loot here.' ELSE notes END,
                    updated_at = sysdatetime()
                WHERE place_id = ?
                """,
                brief,
                1 if store else 0,
                1 if store else 0,
                row[0],
            )
        else:
            cur.execute(
                """
                INSERT INTO dbo.place
                    (place_key, street_name, minimap, exits, brief, is_store, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                place_key(key),
                key[0][:120],
                key[1],
                key[2][:200],
                brief,
                1 if store else 0,
                "General store. Sell loot here." if store else None,
            )
        con.commit()
    return key


def link_places(src, dest, direction: str) -> None:
    if not direction or src == dest:
        return
    ensure_places()
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute("SELECT place_id FROM dbo.place WHERE place_key = ?", place_key(src))
        left = cur.fetchone()
        cur.execute("SELECT place_id FROM dbo.place WHERE place_key = ?", place_key(dest))
        right = cur.fetchone()
        if not left or not right:
            return
        cur.execute(
            """
            MERGE dbo.place_exit AS t
            USING (SELECT ? AS from_place_id, ? AS direction, ? AS to_place_id) AS s
            ON t.from_place_id = s.from_place_id
               AND t.direction = s.direction
               AND t.to_place_id = s.to_place_id
            WHEN MATCHED THEN UPDATE SET seen_count = t.seen_count + 1
            WHEN NOT MATCHED THEN INSERT (from_place_id, direction, to_place_id)
                VALUES (?, ?, ?);
            """,
            left[0], direction[:20], right[0],
            left[0], direction[:20], right[0],
        )
        con.commit()


def rooms_with_street(text: str):
    """Parsed rooms in order, each with the street used for its key."""
    plain = h.plain(text)
    carried = ""
    found = []
    for part in re.split(r"(?m)^>> ", plain):
        parsed = room_map.room_from_block(part)
        if not parsed:
            continue
        street = street_name(parsed, carried)
        if street:
            carried = street
        parsed = dict(parsed)
        parsed["street_name"] = street
        parsed["carried_street"] = carried
        parsed["text"] = part
        cmd = part.splitlines()[0].strip().strip("'\"").lower() if part.splitlines() else ""
        found.append((cmd, parsed))
    return found


def record_current(text: str, direction: str = "") -> str:
    """Save the current room by street and map, and link the step that reached it."""
    rooms = rooms_with_street(text)
    if not rooms:
        room = room_from_text(text)
        if not room:
            return ""
        rooms = [("", room)]
    room = rooms[-1][1]
    key = save_place(room, room.get("text") or text)
    previous = _previous["key"]
    if direction and previous and previous != key:
        link_places(previous, key, direction)
        back = BACK.get(direction)
        if back and re.search(rf"\b{re.escape(back)}\b", key[2]):
            link_places(key, previous, back)
    _previous["key"] = key
    _previous["name"] = location_name(room)
    return f"{key[0]}: {location_name(room)}"


def current_room(text: str):
    rooms = rooms_with_street(text)
    if rooms:
        return rooms[-1][1]
    return room_from_text(text)


def record_history() -> tuple[int, int]:
    """Record every parsed room and successful move from the console logs."""
    ensure_places()
    paths = [Path(r"C:\mud\play-console-before-restart.txt"), CONSOLE]
    rooms = []
    for path in paths:
        if path.exists():
            rooms.extend(rooms_with_street(path.read_text(encoding="utf-8", errors="replace")))
    places = {}
    links = {}
    previous = None
    for cmd, room in rooms:
        key = room_key(room)
        store = is_store(room)
        places[key] = (room, store or places.get(key, (None, False))[1])
        if previous and cmd in DIRS and previous != key:
            failed = re.search(
                r"you can'?t go|cannot go|there is no exit|you are unable",
                room.get("text") or "",
                re.I,
            )
            if not failed:
                links[(previous, cmd, key)] = links.get((previous, cmd, key), 0) + 1
                back = BACK.get(cmd)
                if back and re.search(rf"\b{re.escape(back)}\b", key[2]):
                    links[(key, back, previous)] = links.get((key, back, previous), 0) + 1
        previous = key
    with disc_db.connect() as con:
        cur = con.cursor()
        ids = {}
        for key, (room, store) in places.items():
            brief = clean_brief(room.get("brief") or "")[:240]
            cur.execute("SELECT place_id FROM dbo.place WHERE place_key = ?", place_key(key))
            row = cur.fetchone()
            if row:
                cur.execute(
                    """
                    UPDATE dbo.place
                    SET is_store = CASE WHEN ? = 1 THEN 1 ELSE is_store END,
                        notes = CASE WHEN ? = 1 THEN 'General store. Sell loot here.' ELSE notes END,
                        updated_at = sysdatetime()
                    WHERE place_id = ?
                    """,
                    1 if store else 0,
                    1 if store else 0,
                    row[0],
                )
                ids[key] = row[0]
            else:
                cur.execute(
                    """
                    INSERT INTO dbo.place
                        (place_key, street_name, minimap, exits, brief, is_store, notes)
                    OUTPUT INSERTED.place_id
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    place_key(key),
                    key[0][:120],
                    key[1],
                    key[2][:200],
                    brief,
                    1 if store else 0,
                    "General store. Sell loot here." if store else None,
                )
                ids[key] = cur.fetchone()[0]
        for (src, direction, dest), count in links.items():
            cur.execute(
                """
                MERGE dbo.place_exit AS t
                USING (SELECT ? AS from_place_id, ? AS direction, ? AS to_place_id) AS s
                ON t.from_place_id = s.from_place_id
                   AND t.direction = s.direction
                   AND t.to_place_id = s.to_place_id
                WHEN MATCHED THEN UPDATE SET seen_count = ?
                WHEN NOT MATCHED THEN INSERT (from_place_id, direction, to_place_id, seen_count)
                    VALUES (?, ?, ?, ?);
                """,
                ids[src], direction[:20], ids[dest],
                count,
                ids[src], direction[:20], ids[dest], count,
            )
        con.commit()
    if previous:
        _previous["key"] = previous
    return len(places), len(links)


def command_direction(part: str) -> str:
    lines = part.splitlines()
    cmd = lines[0].strip().strip("'\"") if lines else ""
    if cmd in DIRS:
        return cmd
    followed = re.search(
        r"You follow [^\n.]*?\b(northeast|northwest|southeast|southwest|north|south|east|west|up|down)\b",
        part,
    )
    if followed:
        return followed.group(1).lower()
    return ""


def walked_graph():
    text = h.plain(CONSOLE.read_text(encoding="utf-8", errors="replace"))
    parts = re.split(r"(?m)^>> ", text)
    edges = {}
    names = {}
    prev = None
    current = None
    for part in parts:
        parsed = room_map.room_from_block(part)
        if not parsed:
            continue
        here = room_key(parsed)
        names[here] = parsed
        direction = command_direction(part)
        if direction and prev and prev != here and "obvious exit" in part.lower():
            edges.setdefault(prev, {})
            edges[prev][direction] = here
            back = BACK.get(direction)
            if back and re.search(rf"\b{back}\b", norm(parsed["exits"])):
                edges.setdefault(here, {})
                edges[here].setdefault(back, prev)
        prev = here
        current = here
    return edges, names, current


def route_to_store():
    """Shortest recorded route from the current room to a general store."""
    ensure_places()
    text = CONSOLE.read_text(encoding="utf-8", errors="replace")
    rooms = rooms_with_street(text)
    if not rooms:
        return None, "", []
    current_room = rooms[-1][1]
    current = room_key(current_room)
    if is_store(current_room):
        return [], clean_brief(current_room.get("brief") or ""), []
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT a.street_name, a.minimap, a.exits, e.direction,
                   b.street_name, b.minimap, b.exits, b.brief, b.is_store, e.seen_count
            FROM dbo.place_exit e
            JOIN dbo.place a ON a.place_id = e.from_place_id
            JOIN dbo.place b ON b.place_id = e.to_place_id
            """
        )
        best = {}
        stores = set()
        briefs = {}
        for row in cur.fetchall():
            src = (norm(row[0]), row[1], norm(row[2]))
            dest = (norm(row[4]), row[5], norm(row[6]))
            direction = row[3]
            count = row[9]
            slot = best.setdefault(src, {})
            old = slot.get(direction)
            if old is None or count > old[0] or (count == old[0] and dest < old[1]):
                slot[direction] = (count, dest)
            briefs[dest] = row[7] or ""
            if row[8]:
                stores.add(dest)
    queue = deque([(current, [], [])])
    seen = {current}
    while queue:
        node, path, expected = queue.popleft()
        for direction, (_count, dest) in sorted(
            best.get(node, {}).items(),
            key=lambda item: DIRS.index(item[0]) if item[0] in DIRS else 99,
        ):
            if dest in seen or direction in ("up", "down"):
                continue
            seen.add(dest)
            next_path = path + [direction]
            next_expected = expected + [dest]
            if dest in stores:
                return next_path, briefs.get(dest, ""), next_expected
            queue.append((dest, next_path, next_expected))
    return None, "", []


def burden_percent(text: str):
    hits = list(re.finditer(
        r"You are (?:unburdened|burdened|heavily burdened|extremely burdened) \((\d+)%\)",
        h.plain(text),
        re.I,
    ))
    if not hits:
        return None
    return int(hits[-1].group(1))
