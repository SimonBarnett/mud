from collections import deque
import route_graph as g
from _circhunt import street, key_of

edges = g.graph()
# undirected links between street-like rooms, plus endless/kicklebury/tenth even if street() is picky
def keep(name: str) -> bool:
    low = name.lower()
    if any(b in low for b in ("shop", "store", "stall", "temple", "pub", "house", "foyer", "armoury", "smithy", "vault", "courtyard", "potion", "blood alley", "mended drum")):
        return False
    return street(name) or "endless" in low or "kicklebury" in low or "tenth egg" in low or "attic" in low

adj = {}
for src, hops in edges.items():
    if not keep(src):
        continue
    for direction, dest in hops:
        if not keep(dest) or dest == src:
            continue
        adj.setdefault(src, []).append((direction, dest))
        adj.setdefault(dest, []).append(("?", src))

# component of limping gate
start = next(n for n in adj if "limping gate" in n.lower())
seen = {start}
q = deque([start])
while q:
    here = q.popleft()
    for _d, dest in adj[here]:
        if dest not in seen:
            seen.add(dest)
            q.append(dest)
print("FROM_LIMPING", len(seen))
for word in ("sator", "zeph", "endless", "tenth", "attic", "filigree", "plaza", "headquarters", "kicklebury"):
    print(word, sum(1 for n in seen if word in n.lower()))

# directed coverage DFS from HQ if HQ in adj else from limping, counting steps with backtrack
print("HQ", any("headquarters" in n.lower() for n in adj))
print("SATOR", any("sator square" == n.lower() or n.lower().startswith("sator") for n in seen))
