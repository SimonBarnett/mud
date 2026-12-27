import route_graph
edges = route_graph.graph()
for name, steps in edges.items():
    low = name.lower()
    if "cheap street" in low and ("quirm" in low or "god street" in low):
        print("FROM", name[:150])
        for direction, dest in steps:
            print(" ", direction, "->", dest[:110])
