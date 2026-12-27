"""Hunt the waypoint walk. Fight every street room, then take the saved step."""
import collections

import disc_db
import hunt_loop as h
import route_graph as g

ROUTE = "hq-waypoint-circuit"
BAD = (
    "you can't go",
    "you cannot go",
    "what?",
    "there is no exit",
    "alas, you cannot",
    "that doesn't work",
    "not allowed to be in this room",
    "booted out",
)
BLOCK = (
    "entrance hall of the magical supplies",
    "ground floor hallway of the magical supplies",
    "general administration office",
    "leatherworking tent",
    "unseen university",
    "blood alley",
    "cabbage field",
)


def load():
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
        return [(row[0], row[1] or "") for row in cur.fetchall()]


def save(steps):
    disc_db.save_route(
        ROUTE,
        steps,
        "Hatchett circuit. Third general store is the quaint Filigree Street shop. After the sale, return to Hatchett.",
        "waypoint street circuit",
        "Hunts easy singletons. Starts at Hatchett. Third general store is the Filigree quaint store (south door; Shelox is north). After selling, return to Hatchett. Does not enter the Emporium, the leather tent, Shelox, the Drum, or the University.",
    )


def room() -> str:
    return h.plain(h.latest_room(h.console()))


def room_note() -> str:
    """The room's own sentence, after the latest command echo."""
    text = room()
    low = text.lower()
    cut = max(low.rfind(">> "), low.rfind("queued command"))
    if cut >= 0:
        nl = text.find("\n", cut)
        text = text[nl + 1:] if nl >= 0 else ""
    named = g.name_room(text)
    if named:
        return " ".join(named.split())[:180]
    at = text.lower().rfind("obvious exit")
    body = text[:at] if at >= 0 else text
    return " ".join(body.split())[:180]


def blocked(text: str) -> bool:
    low = text.lower()
    return any(bad in low for bad in BAD)


def hunt_here() -> str:
    pair = h.hp_pair(h.console()[-4000:])
    if pair and pair[0] * 10 < pair[1] * 3:
        h.status(f"skip fight hp {pair[0]}/{pair[1]}")
        return "low"
    here = room()
    ids = h.living_ids(here)
    if ids and "troll" in ids[0].lower():
        h.status(f"skip {ids[0]}")
        return "skip"
    ended = h.fight_room(here)
    if ended == "bail":
        return "bail"
    if ended == "fled":
        return "fled"
    return "ok"


def leg(start_name: str, goal_name: str):
    """Shortest saved steps, skipping the stall that was stored as the market noise."""
    from collections import deque

    have = g.names()
    start = next((n for n in have if n.lower() == start_name.lower()), None)
    if start is None:
        start = next((n for n in have if start_name.lower() in n.lower()), None)
    goal = next((n for n in have if goal_name in n.lower()), None)
    if start is None or goal is None:
        print(f"FAULT no room {start_name[:40]} -> {goal_name[:40]}")
        return None
    if goal.lower() in start.lower():
        return []
    edges = g.graph()
    queue = deque([(start, [])])
    seen = {start}
    while queue:
        here, path = queue.popleft()
        for direction, dest in edges.get(here, []):
            if dest in seen:
                continue
            low = dest.lower()
            if "noise of sator market" in low or "stall" in low:
                continue
            step = path + [(direction, dest)]
            if goal.lower() in low:
                return step
            seen.add(dest)
            queue.append((dest, step))
    print(f"FAULT no linked steps {start_name[:50]} -> {goal_name[:40]}")
    return None


def main() -> None:
    h.send("look")
    here = room().lower()
    if "obvious exit" not in here:
        print("FAULT no room")
        return
    if h.exits_of(room()) == ["west"] and ("counter" in here or "stall" in here):
        h.send("west")
        print("left stall", flush=True)
        here = room().lower()
    steps = load()
    visits = collections.Counter()
    lines = [line for line in room().splitlines() if ">>" not in line and "queued command" not in line.lower()]
    body = "\n".join(lines)
    named = g.identify(body)
    if not named:
        low = " ".join(body.lower().split())
        hits = [n for n in g.names() if g.usable(n) and n.lower() in low]
        named = max(hits, key=len) if hits else ""
    if not named:
        print("FAULT room has no name")
        print(body[:200])
        return
    print(f"HERE {named[:80]}", flush=True)
    path = leg(named, "eastern edge of sator square")
    if path is None:
        return
    hopper = leg("eastern edge of sator square", "this is the west end of hopper street")
    if hopper is None:
        return
    plan = path + hopper
    print(f"HUNT {len(plan)} steps", flush=True)
    while plan:
        low_here = room().lower()
        if (
            "this is a large leatherworking tent" in low_here
            or "entrance hall of the magical supplies" in low_here
            or "hallway of the magical supplies" in low_here
            or "blood alley is" in low_here
            or "cabbage field" in low_here
        ):
            print("FAULT left the street")
            save(steps)
            return
        state = hunt_here()
        burst = 3 if state == "bail" else 1
        for _ in range(burst):
            if not plan:
                break
            direction, dest = plan.pop(0)
            found = h.exits_of(room())
            if direction not in found:
                print(f"FAULT missing {direction} exits={found}")
                save(steps)
                return
            blob = room_note().lower()
            if direction == "east" and "eastern edge of sator" in blob:
                print("FAULT east would enter the emporium")
                save(steps)
                return
            if direction == "west" and blob.startswith("this is the centre of sator"):
                print("FAULT west would enter the university")
                save(steps)
                return
            chunk = h.send(direction)
            if blocked(chunk):
                print(f"FAULT blocked {direction}")
                save(steps)
                return
            note = room_note()
            key = note.lower()[:80]
            visits[key] += 1
            if visits[key] > 2:
                print(f"FAULT third visit {note[:80]}")
                save(steps)
                return
            steps.append((direction, note))
            save(steps)
            print(f"{len(steps)} {direction} {state}", flush=True)
            if "eastern edge of sator square" in note.lower():
                print("HIT emporium street", flush=True)
            if "west end of hopper street" in note.lower():
                print("HIT hopper street", flush=True)
                return
            if state == "bail":
                state = "bail"
            else:
                break
    print("FAULT hopper not reached")
    save(steps)


if __name__ == "__main__":
    main()
