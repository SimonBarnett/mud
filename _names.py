import route_graph as g

edges = g.graph()
needles = ("zeph", "egg", "tenth", "endless", "sator", "kicklebury", "sartorn", "limping", "onion")
names = list(edges)
for needle in needles:
    hits = [n for n in names if needle in n.lower()]
    print(needle, len(hits))
    for n in hits[:3]:
        print(" ", n[:120])
print("NODES", len(names), "EDGES", sum(len(v) for v in edges.values()))
