"""Walk the saved deterministic street span. Fix one bad step, then continue that list."""
import re
import sys

import disc_db
import hunt_loop as h
from _circhunt import BACK, fresh_room, sell_if_store
from _span import FORBIDDEN, ORDER, ROUTE, START

def load():
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            SELECT s.direction, s.note
            FROM dbo.route r
            JOIN dbo.route_step s ON s.route_id = r.route_id
            WHERE r.name = ?
            ORDER BY s.step_no
            """,
            ROUTE,
        )
        return [(row[0], row[1] or "") for row in cur.fetchall()]


def rewrite(step_no: int, direction: str) -> None:
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute(
            """
            UPDATE s SET direction = ?
            FROM dbo.route_step s
            JOIN dbo.route r ON r.route_id = s.route_id
            WHERE r.name = ? AND s.step_no = ?
            """,
            direction,
            ROUTE,
            step_no,
        )
        con.commit()


def off_street(room: str, direction: str) -> bool:
    low = room.lower()
    if "entrance to the headquarters" in low and direction in ("northwest", "southwest"):
        return True
    if direction == "down" and "wooden hatch" not in low:
        return True
    if direction == "up":
        return True
    if direction == "east" and "eastern edge" in low and "sator" in low:
        return True
    if direction == "west" and "centre of sator square" in low and "unseen university" in low:
        return True
    at = low.rfind("obvious exit")
    body = low[:at] if at >= 0 else low
    for part in re.split(r"[.;]| while ", body):
        if not re.search(rf"\b{direction}\b", part):
            continue
        if any(word in part for word in FORBIDDEN):
            return True
    return False


def choose(room: str, found: list[str], last: str) -> str:
    back = BACK.get(last or "")
    for direction in ORDER:
        if direction in found and direction != back and not off_street(room, direction):
            return direction
    return ""


def hunt(start: int = 0) -> None:
    steps = load()
    print(f"STEPS {len(steps)}", flush=True)
    last = steps[start - 1][0] if start else ""
    fixed: dict[int, str] = {}
    i = start
    while i < len(steps):
        step, note = steps[i]
        room = fresh_room()
        if "obvious exit" not in room.lower():
            h.halt("no room")
        if sell_if_store(room):
            room = fresh_room()
            if "obvious exit" not in room.lower():
                h.halt("no room")
        ids = h.living_ids(room)
        if ids and "troll" in ids[0].lower():
            h.status(f"skip {ids[0]}")
        else:
            h.fight_room(room)
        found = h.exits_of(room)
        if step not in found or off_street(room, step):
            new = choose(room, found, last)
            if not new or fixed.get(i) == new:
                h.halt(f"no street exit at {i + 1} exits={found}")
            rewrite(i + 1, new)
            steps[i] = (new, note)
            fixed[i] = new
            print(f"FIX {i + 1} {new}", flush=True)
            continue
        chunk = h.send(step)
        if any(bad in chunk.lower() for bad in ("can't go", "cannot go", "what?")):
            h.halt(f"blocked {step}")
        last = step
        i += 1
        print(f"{i} {step}", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    hunt(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
