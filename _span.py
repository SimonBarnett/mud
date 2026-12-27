"""One deterministic street list from the Palace Guard entrance. No walking."""
import route_graph as g
import disc_db
from _circhunt import BACK, key_of, street

START = "Palace Guard headquarters entrance"
ROUTE = "hq-street-span"
ORDER = (
    "northeast", "southeast", "southwest", "northwest",
    "north", "south", "east", "west", "up", "down",
)
FORBIDDEN = (
    "unseen university", "magical supplies", "emporium", "all jolson",
    "guild", "assassin", "thieves", "mended drum", "blood alley",
    "brass bridge", "temple", "stall", "watch house", "quarry",
    "pitts", "hippo", "message room", "courtyard", "pub", "wine",
    "shed", "vault", "shop", "store", "foyer", "bank", "armoury",
    "jolson", "smithy", "bedroom", "forge", "staircase", "house",
)


def allowed(name: str, src: str | None = None, direction: str | None = None) -> bool:
    low = name.lower()
    if not street(name):
        return False
    if any(word in low for word in FORBIDDEN):
        return False
    if key_of(name) == key_of(START) or name == START:
        return True
    if src and (key_of(src) == key_of(START) or src == START):
        if direction in ("northwest", "southwest"):
            return False
    return True


def edges():
    out = {}
    for src, hops in g.graph().items():
        if not allowed(src):
            continue
        for direction, dest in hops:
            if not allowed(dest, src, direction):
                continue
            if key_of(src) == key_of(dest):
                continue
            out.setdefault(src, []).append((direction, dest))
    for src in out:
        out[src].sort(key=lambda hop: (ORDER.index(hop[0]) if hop[0] in ORDER else 99, hop[1]))
    return out


def unused(node: str, seen: set[str], graph: dict) -> bool:
    return any(dest not in seen for _direction, dest in graph.get(node, []))


def build():
    graph = edges()
    if START not in graph and not any(key_of(n) == key_of(START) for n in graph):
        raise SystemExit("no street edges from the headquarters entrance")
    start = START if START in graph else next(n for n in graph if key_of(n) == key_of(START))
    seen = {start}
    steps: list[tuple[str, str]] = []

    def walk(node: str) -> None:
        for direction, dest in graph.get(node, []):
            if dest in seen:
                continue
            steps.append((direction, dest[:180]))
            seen.add(dest)
            walk(dest)
            if unused(node, seen, graph):
                steps.append((BACK[direction], node[:180]))

    walk(start)
    return steps, len(seen)


def main() -> None:
    steps, rooms = build()
    disc_db.save_route(
        ROUTE,
        steps,
        "Deterministic street span from the Palace Guard entrance. Returns only to reach an unused street.",
        "deterministic street hunt",
        "Fixed direction list. First walk confirms each step. Streets only.",
    )
    print(f"STEPS {len(steps)} ROOMS {rooms}", flush=True)


if __name__ == "__main__":
    main()
