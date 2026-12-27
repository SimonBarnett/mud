import route_graph as g
from _span import build, allowed

steps, rooms = build()
print("STEPS", len(steps), "ROOMS", rooms)
edges = g.graph()
print("GRAPH_NODES", len(edges))
needles = ("sator", "zeph", "endless", "tenth", "kicklebury", "attic", "filigree", "brewer", "plead", "flood", "holofernes", "body street", "sheer", "gods' collar", "welcome soap")
names = list(edges)
for needle in needles:
    hits = [n for n in names if needle in n.lower() and allowed(n)]
    print(f"HIT {needle} {len(hits)}")
    for n in hits[:4]:
        print(" ", n[:110])
# landmarks in the walk notes
blob = " | ".join(dest.lower() for _d, dest in steps)
for needle in needles:
    print("INWALK", needle, blob.count(needle))
