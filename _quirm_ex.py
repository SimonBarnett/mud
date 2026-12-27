import route_graph
edges = route_graph.graph()
for name, steps in edges.items():
    if "quirm" in name.lower() and "attic" in name.lower():
        print("FROM", name[:140])
        for direction, dest in steps:
            print(" ", direction, "->", dest[:120])
print("---INTO---")
for name, steps in edges.items():
    for direction, dest in steps:
        if "quirm" in dest.lower() and "attic" in dest.lower():
            print(direction, "from", name[:100])
