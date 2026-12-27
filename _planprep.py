"""Print street components and candidate rooms for the waypoint route."""
import collections
import route_graph as g
from _circhunt import street, key_of, START

BAN = (
    "blood alley", "brass bridge", "cabbage", "tiny town", "quarry",
    "unseen university", "magical supplies", "mended drum", "drum pub",
    "courtyard", "all jolson", "jolson", "fools' guild", "guild of fools",
    "thieves", "unreal estate", "smithy", "watch house", "training area",
    "barbican vault", "armoury", "palace interior",
)

def banned(name: str) -> bool:
    low = name.lower()
    return any(b in low for b in BAN)

edges = g.graph()
# undirected components on street-like or allowed shop rooms
ALLOW_SHOP = (
    "filigree general store",
    "this quaint store on filigree street",
    "sartorn and son",
    "this is a large leatherworking tent",
    "this is a small ankh-morpork second hand",
)

def allowed(name: str) -> bool:
    if not g.usable(name) or banned(name):
        return False
    if street(name) or key_of(name) == key_of(START):
        return True
    low = name.lower()
    return any(s in low for s in ALLOW_SHOP)

nodes = {n for n in edges if allowed(n)}
for src, outs in edges.items():
    for _d, dest in outs:
        if allowed(dest):
            nodes.add(dest)

adj = collections.defaultdict(set)
for src, outs in edges.items():
    if src not in nodes:
        continue
    for _d, dest in outs:
        if dest in nodes:
            adj[src].add(dest)
            adj[dest].add(src)

seen = set()
comps = []
for n in nodes:
    if n in seen:
        continue
    stack = [n]
    seen.add(n)
    comp = []
    while stack:
        here = stack.pop()
        comp.append(here)
        for nxt in adj[here]:
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    comps.append(comp)
comps.sort(key=len, reverse=True)
print("allowed", len(nodes), "components", len(comps))
print("sizes", [len(c) for c in comps[:15]])
keys = (
    "headquarters", "leather", "broken moon", "sator", "hopper", "euphrasy",
    "esoteric", "zeph", "hubward", "widdersh", "sartorn", "scabbard",
    "onion", "losing", "minc", "contract", "bridge", "filigree", "quaint",
    "second hand", "dolly", "endless", "gate",
)
for i, comp in enumerate(comps[:8]):
    hits = [name for name in comp if any(k in name.lower() for k in keys)]
    print(f"\nCOMP {i} n={len(comp)} hits={len(hits)}")
    for name in sorted(hits, key=str.lower)[:40]:
        print(" ", name[:140].replace("\n", " "))
