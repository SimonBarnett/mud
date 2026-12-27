import route_graph as g

edges = g.graph()
endless = [n for n in edges if "endless" in n.lower()]
print("ENDLESS", len(endless))
for n in endless:
    hops = edges.get(n, [])
    print("---", n[:110])
    for d, dest in hops:
        mark = "ENDLESS" if "endless" in dest.lower() else ""
        print(f"  {d:12} {dest[:90]} {mark}")
