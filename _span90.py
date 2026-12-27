"""Continue hq-street-span onto streets not already in the route.

A direction whose destination is already known is not walked. A room is not
entered again. There is no west-then-east probe and no retreat through a room
already walked.
"""
import time

import disc_db
import hunt_loop as h
import route_graph as g
from _circhunt import BACK, fresh_room, sell_if_store
from _dethunt import off_street
from _span import ORDER, ROUTE

LIMIT = 90 * 60
SKIP = (
    "lit up", "waxing", "waning", "crescent", "standing here", "sitting here",
    "sings", "says", "asks", "exclaims", "calls upon", "shouts", "yells",
    "whispers", "mutters", "grunts", "laughs", "warble",
)


def names_longest() -> list[str]:
    return sorted((name.lower() for name in g.names() if g.usable(name)), key=len, reverse=True)


def room_key(room: str, saved: list[str]) -> str:
    low = h.plain(room).lower()
    for name in saved:
        if name in low:
            return name[:180]
    sentences = g.room_sentences(low)
    good = [s for s in sentences if not any(word in s for word in SKIP)]
    return good[0][:180] if good else ""


def load_steps() -> list[tuple[str, str]]:
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT s.direction, s.note
            FROM dbo.route_step s
            JOIN dbo.route r ON r.route_id = s.route_id
            WHERE r.name = ?
            ORDER BY s.step_no
            """,
            ROUTE,
        )
        return [(row[0], (row[1] or "").lower()[:180]) for row in cur.fetchall()]


def load_edges(steps: list[tuple[str, str]]) -> dict[tuple[str, str], str]:
    edges: dict[tuple[str, str], str] = {}
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT l.name, e.direction, e.to_name
            FROM dbo.location l
            JOIN dbo.location_exit e ON e.from_location_id = l.location_id
            """
        )
        for src, direction, dest in cur.fetchall():
            if src and direction and dest:
                edges[(src.lower()[:180], direction)] = dest.lower()[:180]
    for (direction, note), (_nxt, arrived) in zip(steps, steps[1:]):
        if note and arrived:
            edges[(note, direction)] = arrived
    return edges


def append(direction: str, note: str) -> int:
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute("SELECT route_id FROM dbo.route WHERE name = ?", ROUTE)
        route_id = cur.fetchone()[0]
        cur.execute(
            "SELECT COALESCE(MAX(step_no), 0) FROM dbo.route_step WHERE route_id = ?",
            route_id,
        )
        number = cur.fetchone()[0] + 1
        cur.execute(
            "INSERT INTO dbo.route_step (route_id, step_no, direction, note) VALUES (?, ?, ?, ?)",
            route_id,
            number,
            direction[:20],
            note[:180],
        )
        con.commit()
    return number


def street_exits(room: str) -> list[str]:
    found = h.exits_of(room)
    return [d for d in ORDER if d in found and not off_street(room, d)]


def main() -> None:
    saved = names_longest()
    steps = load_steps()
    edges = load_edges(steps)
    visited = {note for _direction, note in steps if note}
    print(f"VISITED {len(visited)}", flush=True)
    started = time.time()
    last_alive = started
    came = ""
    while time.time() - started < LIMIT:
        if time.time() - last_alive >= 600:
            print(f"ALIVE {int((time.time() - started) / 60)}m", flush=True)
            last_alive = time.time()
        room = fresh_room()
        if "obvious exit" not in room.lower():
            h.halt("no room")
        if sell_if_store(room):
            room = fresh_room()
        key = room_key(room, saved)
        if not key:
            h.halt("no room key")
        visited.add(key)
        ids = h.living_ids(room)
        if ids and any(word in ids[0].lower() for word in ("troll", "old lady", "old ladies")):
            h.status(f"skip {ids[0]}")
        else:
            h.fight_room(room)
        forward = []
        for direction in street_exits(room):
            if direction == came:
                continue
            dest = edges.get((key, direction), "")
            if dest and dest in visited:
                continue
            forward.append(direction)
        if not forward:
            print("DONE no unused street", flush=True)
            return
        step = forward[0]
        chunk = h.send(step)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            h.halt(f"blocked {step}")
        arrived = fresh_room()
        new = room_key(arrived, saved)
        if not new:
            h.halt("no room key")
        edges[(key, step)] = new
        back = BACK.get(step, "")
        if back:
            edges[(new, back)] = key
        if new in visited:
            # The exit is known now. Step back once and try a different exit.
            # Neither step is added to the route.
            if back and back in h.exits_of(arrived):
                h.send(back)
            print(f"KNOWN {step} visited", flush=True)
            came = ""
            continue
        number = append(step, key)
        visited.add(new)
        came = BACK.get(step, "")
        print(f"{number} {step}", flush=True)
    print("DONE 90m", flush=True)


if __name__ == "__main__":
    main()
