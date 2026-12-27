"""One fixed street route through the waypoints the exit graph can reach.

A room is used at most twice. Direction ties break in compass order.
Missing waypoints are printed as FAULT and are not invented.
"""
import collections
from collections import deque

import disc_db
from _planroute import DIRS, banned, clean

BACK = {
    "north": "south", "south": "north", "east": "west", "west": "east",
    "northeast": "southwest", "southwest": "northeast",
    "northwest": "southeast", "southeast": "northwest",
}
START = "Palace Guard headquarters entrance"
SKIP = (
    "leatherworking tent",
    "palace guard courtyard",
    "palace guard message room",
    "guild courtyard",
)


def load():
    disc_db.ensure()
    with disc_db.connect() as con:
        cur = con.cursor()
        cur.execute("SELECT name FROM dbo.location")
        locs = [row[0] for row in cur.fetchall()]
        cur.execute(
            """
            SELECT l.name, e.direction, e.to_name
            FROM dbo.location l
            JOIN dbo.location_exit e ON e.from_location_id = l.location_id
            WHERE e.to_name IS NOT NULL
            """
        )
        exits = cur.fetchall()
    by = collections.defaultdict(list)
    for name in locs:
        if banned(name) or any(s in clean(name).lower() for s in SKIP):
            continue
        by[clean(name).lower()].append(name)
    uniq = {key: vals[0] for key, vals in by.items() if len(vals) == 1 and key}
    adj = collections.defaultdict(list)
    have = collections.defaultdict(set)
    for src, direction, dest in exits:
        if direction not in BACK:
            continue
        sk, dk = clean(src).lower(), clean(dest).lower()
        if sk not in uniq or dk not in uniq or sk == dk:
            continue
        src_n, dest_n = uniq[sk], uniq[dk]
        if any(s in clean(src_n).lower() for s in SKIP) or any(s in clean(dest_n).lower() for s in SKIP):
            continue
        if (direction, dest_n) not in have[src_n]:
            have[src_n].add((direction, dest_n))
            adj[src_n].append((direction, dest_n))
        rev = BACK[direction]
        if (rev, src_n) not in have[dest_n]:
            have[dest_n].add((rev, src_n))
            adj[dest_n].append((rev, src_n))
    for src, outs in list(adj.items()):
        adj[src] = sorted(set(outs), key=lambda item: DIRS.index(item[0]))
    return adj


def one(nodes, text):
    hits = [name for name in nodes if text in clean(name).lower()]
    if len(hits) != 1:
        print(f"FAULT match {text!r} hits={len(hits)}")
        for hit in hits[:4]:
            print(" ", clean(hit)[:100])
        return None
    return hits[0]


def bfs(adj, start, goal, visits):
    if start == goal:
        return []
    blocked = {name for name, count in visits.items() if count >= 2}
    prev = {start: None}
    queue = deque([start])
    while queue:
        here = queue.popleft()
        for direction, dest in adj.get(here, []):
            if dest in prev or dest in blocked:
                continue
            prev[dest] = (here, direction)
            if dest == goal:
                path = []
                cur = dest
                while cur != start:
                    path.append(cur)
                    cur = prev[cur][0]
                path.reverse()
                return path
            queue.append(dest)
    return None


def can_chain(adj, pos, goals, visits):
    vis = visits.copy()
    for goal in goals:
        path = bfs(adj, pos, goal, vis)
        if path is None:
            return False
        for room in path:
            vis[room] += 1
        pos = goal
    return True


def main():
    adj = load()
    nodes = set(adj)
    for outs in adj.values():
        for _d, dest in outs:
            nodes.add(dest)
    if START not in nodes:
        print("FAULT start missing")
        return
    goals = []
    for label, text in (
        ("leather shop, plaza", "here on the west side of the plaza of broken moons"),
        ("magic emporium, sator", "eastern edge of sator square"),
        ("hopper street", "west end of hopper street"),
        ("esoteric street", "upper broadway at esoteric street"),
        ("widdershins broadway", "widdershins broadway"),
        ("sartorn", "sartorn and son scabbard store"),
        ("filigree store", "quaint store on filigree street"),
        ("hatchett", "palace guard headquarters entrance"),
    ):
        room = one(nodes, text)
        if room is None:
            print(f"FAULT waypoint {label}")
            continue
        goals.append((label, room))
    print("FAULT zephire general store: no linked room")
    print("FAULT hubwards gate: saved exits are empty or the cabbage fields")
    print("FAULT widdershins gate: no saved gate room")
    print("FAULT onion gate: no linked room")
    print("FAULT mincing general store: no linked room")
    print("FAULT contract bridge: no linked room")
    print("FAULT new bridge: no saved room")
    print("FAULT euphrasy street: saved rooms have no destination on their exits")

    seen = set()
    stack = [START]
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        for _d, dest in adj.get(cur, []):
            stack.append(dest)
    print("component", len(seen))
    for label, room in goals:
        print(("IN " if room in seen else "OUT "), label)

    by_label = dict(goals)
    print("from start to widdershins", len(bfs(adj, START, by_label["widdershins broadway"], collections.Counter()) or []))
    print("from esoteric to widdershins", bfs(adj, by_label["esoteric street"], by_label["widdershins broadway"], collections.Counter()))
    print("esoteric exits", [(d, clean(n)[:50]) for d, n in adj.get(by_label["esoteric street"], [])])

    vis = collections.Counter()
    pos = START
    for label, room in goals:
        path = bfs(adj, pos, room, vis)
        print(f"leg {label} steps {None if path is None else len(path)}")
        if not path and pos != room:
            break
        for room_on in path:
            vis[room_on] += 1
        pos = room
    hot = sorted(((count, clean(name)[:80]) for name, count in vis.items() if count >= 3), reverse=True)
    print("shortest-chain triples", len(hot))
    for count, name in hot[:15]:
        print(f"  {count} {name}")

    visits = collections.Counter({START: 1})
    here = START
    steps = []
    for index, (label, room) in enumerate(goals):
        later = [item[1] for item in goals[index:]]
        guard = 0
        while here != room:
            guard += 1
            if guard > 2500:
                print(f"FAULT loop before {label}")
                return
            options = []
            for direction, dest in adj.get(here, []):
                if visits[dest] >= 2:
                    continue
                options.append((visits[dest], DIRS.index(direction), direction, dest))
            options.sort()
            chosen = None
            for _used, _order, direction, dest in options:
                trial = visits.copy()
                trial[dest] += 1
                if can_chain(adj, dest, later, trial):
                    chosen = (direction, dest)
                    break
            if chosen is None:
                print(f"FAULT no street continuation before {label} from {clean(here)[:80]}")
                return
            direction, dest = chosen
            steps.append((direction, dest))
            visits[dest] += 1
            here = dest
        print(f"HIT {label} at step {len(steps)} visits={visits[room]}")

    twice = sum(1 for count in visits.values() if count == 2)
    once = sum(1 for count in visits.values() if count == 1)
    over = [name for name, count in visits.items() if count > 2]
    print(f"STEPS {len(steps)} ONCE {once} TWICE {twice} OVER {len(over)} TOUCHED {len(visits)} NODES {len(nodes)}")
    if over:
        print("FAULT visit cap")
        return
    disc_db.save_route(
        "hq-waypoint-circuit",
        [(direction, clean(dest)[:180]) for direction, dest in steps],
        "Fixed street route from Hatchett through the linked waypoints. At most two visits.",
        "waypoint street circuit",
        "Deterministic. Fault and stop if a step is not a printed exit. Does not include the unlinked gates and shops.",
    )
    print("SAVED hq-waypoint-circuit")


if __name__ == "__main__":
    main()
