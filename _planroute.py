"""Deterministic street route through the named waypoints. Prints the plan. Does not walk."""
import collections
import re

import disc_db
import route_graph as g
from _circhunt import START

DIRS = (
    "north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest",
    "backward",
)

# Rooms we may stand in. A mention of a forbidden place is not enough;
# the room itself has to be that place.
BAN_ROOM = (
    "blood alley is",
    "brass bridge",
    "cabbage field",
    "tiny town",
    "quarry lane",
    "entrance hall of the magical supplies",
    "ground floor hallway of the magical supplies",
    "first floor landing of the magical supplies",
    "general administration office for the magical supplies",
    "spiked wall of the unseen university",
    "northeastern gate of the unseen university",
    "mended drum",
    "palace guard courtyard",
    "palace guard message room",
    "guild courtyard",
    "training area",
    "barbican vault",
    "armoury retail",
    "armoury weapons",
    "unreal estate",
    "watch house",
    "booking room",
)

# Enter these on purpose. They are the sell stops and the scabbard shop.
ENTER_OK = (
    "quaint store on filigree",
    "filigree general store",
    "sartorn and son",
    "second hand shop",
    "hartley",
)


def clean(name: str) -> str:
    lines = []
    for line in (name or "").replace("\r", "").split("\n"):
        letters = sum(ch.isalpha() for ch in line)
        if letters >= 12:
            lines.append(line)
    text = " ".join(lines) if lines else (name or "")
    text = re.sub(r"\x1b\[[0-9;]*m", "", text)
    text = text.replace("39;", " ")
    return " ".join(text.split())


def banned(name: str) -> bool:
    low = clean(name).lower()
    if any(ok in low for ok in ENTER_OK):
        return False
    return any(b in low for b in BAN_ROOM)


def main() -> None:
    raw = g.graph()
    # graph() already dropped unusable names. Pull every confirmed exit and relink on cleaned text.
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
            WHERE e.to_name IS NOT NULL AND e.direction IS NOT NULL
            """
        )
        exits = cur.fetchall()

    by_clean = collections.defaultdict(list)
    for name in locs:
        if banned(name):
            continue
        by_clean[clean(name).lower()].append(name)
    # unique cleaned names only
    uniq = {key: vals[0] for key, vals in by_clean.items() if len(vals) == 1 and key}

    adj = collections.defaultdict(list)  # canon -> [(dir, canon)]
    for src, direction, dest in exits:
        if direction not in DIRS:
            continue
        sk = clean(src).lower()
        dk = clean(dest).lower()
        if sk not in uniq or dk not in uniq or sk == dk:
            continue
        if banned(src) or banned(dest):
            continue
        adj[uniq[sk]].append((direction, uniq[dk]))

    # dedupe
    for src, outs in list(adj.items()):
        seen = set()
        keep = []
        for item in outs:
            if item not in seen:
                seen.add(item)
                keep.append(item)
        adj[src] = sorted(keep, key=lambda item: DIRS.index(item[0]))

    nodes = set(adj)
    for outs in adj.values():
        for _d, dest in outs:
            nodes.add(dest)
    print("nodes", len(nodes), "edge-sources", len(adj))

    def component(start):
        if start not in nodes and start not in adj:
            return []
        seen = set()
        stack = [start]
        while stack:
            here = stack.pop()
            if here in seen:
                continue
            seen.add(here)
            for _d, dest in adj.get(here, []):
                if dest not in seen:
                    stack.append(dest)
        return seen

    start = None
    for name in nodes:
        if "palace guard headquarters entrance" in name.lower() or clean(name).lower().startswith("this is the entrance to the headquarters"):
            start = name
            break
    print("START", None if not start else clean(start)[:100])
    if start:
        print("start component", len(component(start)))

    queries = [
        "headquarters",
        "leatherworking",
        "west side of the plaza",
        "eastern edge of sator",
        "hopper street",
        "euphrasy",
        "esoteric street",
        "zephire",
        "second hand",
        "hubwards gate",
        "widdershins",
        "sartorn",
        "onion",
        "losing street",
        "mincing",
        "hartley",
        "contract bridge",
        "new bridge",
        "quaint store",
        "filigree",
    ]
    print("\nCANDIDATES")
    for q in queries:
        hits = [clean(n)[:110] for n in nodes if q in clean(n).lower()]
        print(f"  {q} {len(hits)}")
        for hit in hits[:6]:
            print("   ", hit)


if __name__ == "__main__":
    main()
