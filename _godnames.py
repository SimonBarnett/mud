import route_graph
for name in route_graph.names():
    low = name.lower()
    if "god street" in low or "short street" in low or "heroes" in low:
        print(name[:150])
