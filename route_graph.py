"""Linked rooms and the shortest walk between two saved locations.

A hunt can call shortest() and get directions. An exit counts only when
to_name is the name of a saved location. Notes on an existing room are left
alone.
"""
import re

import disc_db

def _connect():
    disc_db.ensure()
    return disc_db.connect()


def save_room(name: str, exits: dict, note: str = "") -> None:
    """exits: direction -> destination name, or '' when the far room is unknown."""
    name = name[:180]
    with _connect() as con:
        cur = con.cursor()
        cur.execute("SELECT location_id, notes FROM dbo.location WHERE name = ?", name)
        row = cur.fetchone()
        if row:
            here = row[0]
            if note and not row[1]:
                cur.execute(
                    "UPDATE dbo.location SET notes = ?, updated_at = sysdatetime() WHERE location_id = ?",
                    note[:400],
                    here,
                )
        else:
            cur.execute(
                "INSERT INTO dbo.location (name, notes) OUTPUT INSERTED.location_id VALUES (?, ?)",
                name,
                (note or None),
            )
            here = cur.fetchone()[0]
        for direction, dest in exits.items():
            direction = direction[:20]
            dest = (dest or "")[:180]
            cur.execute(
                """
                MERGE dbo.location_exit AS t
                USING (SELECT ? AS from_location_id, ? AS direction) AS s
                ON t.from_location_id = s.from_location_id AND t.direction = s.direction
                WHEN MATCHED THEN UPDATE SET to_name = COALESCE(?, t.to_name), confirmed = 1
                WHEN NOT MATCHED THEN INSERT (from_location_id, direction, to_name)
                    VALUES (?, ?, ?);
                """,
                here,
                direction,
                dest or None,
                here,
                direction,
                dest or None,
            )
        con.commit()


def names():
    with _connect() as con:
        cur = con.cursor()
        cur.execute("SELECT name FROM dbo.location")
        return [row[0] for row in cur.fetchall()]


FILLER = (
    "either this neighbourhood",
    "several groups of people",
    "quite a few people",
    "one or two people",
    "it is a ",
    "with few people about",
)
# Longer phrases win. A bare "plaza of broken moons" is inside every plaza room.
SPECIFIC = (
    "southwest side of the plaza of broken moons",
    "east side of the plaza of broken moons",
    "south side of the plaza of broken moons",
    "northwest corner of the plaza of broken moons",
    "middle of the plaza of broken moons",
    "plaza of broken moons is all around",
    "huge open area where the plaza of broken moons combines",
    "northeastern side of the maul",
    "southwestern point of the maul",
    "middle of the maul",
    "southeast corner of turnwise broadway and the maul",
    "turnwise broadway at the upper broadway fork",
    "turnwise broadway by the east wall",
    "turnwise broadway at the barbican arch",
    "northwestern extreme of upper broadway",
    "southwest side of the plaza of broken moons",
)


_SPEECH = (
    " says", " asks", " exclaims", " shouts", " whispers", " yells",
    " moves ", " arrives ", " leaves ", " scoops ",
)


def usable(name: str) -> bool:
    low = name.lower().strip()
    if not low or low[0] in "&*|\\/@+$":
        return False
    if any(mark in name for mark in "&|$") or "@" in name or "39;" in low:
        return False
    if low.startswith("queued command") or "obvious exit" in low or "draw cutlass" in low or low.startswith(">>"):
        return False
    if any(word in low for word in _SPEECH):
        return False
    if any(phrase in low for phrase in ("it is a ", "wander past", "several groups of people", "one or two people", "quite a few people")):
        return False
    return not any(low.startswith(prefix) for prefix in FILLER)


GENERIC = ("plaza of broken moons", "sator square", "the maul", "turnwise broadway")


_MAP = re.compile(r"(?:^|\s)(?:\S*[$&|@]\S*|[x*+/\\.-]{2,})(?=\s|$)")


def room_sentences(text: str) -> list[str]:
    """Room description only. The map, crowd footer, weather, and speech are dropped."""
    low = _MAP.sub(" ", text.lower())
    low = re.sub(r"queued command:[^>]*>", " ", low)
    low = " ".join(low.split())
    at = low.rfind("obvious exit")
    prose = low[:at] if at >= 0 else low
    sentences = []
    for bit in prose.split("."):
        clean = " ".join(bit.split()).strip(" ,+-*/\\$&|")
        if len(clean) < 25 or any(clean.startswith(prefix) for prefix in FILLER):
            continue
        if clean.startswith(("you ", "there are ", "a voice")):
            continue
        if any(word in clean for word in _SPEECH):
            continue
        sentences.append(clean)
    return sentences


def _name_hit(name: str, sentence: str) -> bool:
    """A saved name matches when this sentence is that room, not a mention of it."""
    low = name.lower()
    if low in GENERIC or not usable(name):
        return False
    body = sentence
    for lead in ("this is the ", "this is ", "you are on the ", "you are at the ", "you are in the ", "the ", "a "):
        if body.startswith(lead):
            body = body[len(lead):]
            break
    return body == low or body.startswith(low + " ") or body.startswith(low + ",")


def name_room(text: str) -> str:
    """Stable room name from this room's own sentences, not the stock footer."""
    sentences = [
        sentence for sentence in room_sentences(text)
        if not sentence.startswith("queued command")
    ]
    saved = [name for name in names() if any(_name_hit(name, sentence) for sentence in sentences)]
    if saved:
        return max(saved, key=len)
    return sentences[0][:180] if sentences else ""


def identify(body: str) -> str:
    """Saved name of this room. Empty when this description is not in the database."""
    name = name_room(body)
    return name if _saved(name) else ""


def _saved(name: str) -> bool:
    return bool(name) and name in set(names())


def resolve(query: str) -> str:
    """One saved location for a hunt target. Empty when the query matches several."""
    low = query.lower().strip()
    have = names()
    exact = [name for name in have if name.lower() == low]
    if len(exact) == 1:
        return exact[0]
    hits = [name for name in have if low in name.lower()]
    if len(hits) == 1:
        return hits[0]
    return ""


def graph():
    with _connect() as con:
        cur = con.cursor()
        cur.execute("SELECT name FROM dbo.location")
        known = {row[0] for row in cur.fetchall()}
        cur.execute(
            """
            SELECT l.name, e.direction, e.to_name
            FROM dbo.location l
            JOIN dbo.location_exit e ON e.from_location_id = l.location_id
            WHERE e.to_name IS NOT NULL
            """
        )
        edges = {}
        for src, direction, dest in cur.fetchall():
            if dest in known and dest != src and usable(src) and usable(dest):
                edges.setdefault(src, []).append((direction, dest))
        return edges


def shortest(start: str, goal: str):
    """Directions from start to goal. Each step is (direction, room name)."""
    from collections import deque

    if start == goal:
        return []
    edges = graph()
    queue = deque([(start, [])])
    seen = {start}
    while queue:
        here, path = queue.popleft()
        for direction, dest in edges.get(here, []):
            if dest in seen:
                continue
            step = path + [(direction, dest)]
            if dest == goal:
                return step
            seen.add(dest)
            queue.append((dest, step))
    return None
