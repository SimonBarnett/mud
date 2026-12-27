from collections import deque
import route_graph as g
from _circhunt import street

edges = g.graph()
# undirected adjacency of street nodes only
nodes = [n for n in edges if street(n)]
# also dests that are street
adj = {n: [] for n in nodes}
for src, hops in edges.items():
    if src not in adj:
        continue
    for direction, dest in hops:
        if dest in adj and dest != src:
            adj[src].append((direction, dest))

seen = set()
comps = []
for n in adj:
    if n in seen:
        continue
    q = deque([n])
    seen.add(n)
    comp = []
    while q:
        here = q.popleft()
        comp.append(here)
        for _d, dest in adj.get(here, []):
            if dest not in seen:
                seen.add(dest)
                q.append(dest)
    comps.append(comp)
comps.sort(key=len, reverse=True)
print("STREET_NODES", len(adj), "COMPS", len(comps))
for comp in comps[:8]:
    print("SIZE", len(comp), "SAMPLE", comp[0][:80])

def has(comp, word):
    return sum(1 for n in comp if word in n.lower())

big = comps[0]
for word in ("sator", "zeph", "endless", "tenth", "filigree", "kicklebury", "attic", "plaza", "maul"):
    print("BIG", word, has(big, word))

# any zeph-like
for n in edges:
    low = n.lower()
    if "green" in low or "zeph" in low or "dolly" in low or "second-hand" in low or "second hand" in low:
        print("MAYBE", n[:140])
