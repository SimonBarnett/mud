import route_graph as g
edges = g.graph()
needles = ("peasant", "filigree", "headquarters", "cheapside", "rime", "contract", "brewer", "hubward", "esoteric", "zeph", "dolly", "leather", "sator", "sartorn", "endless street at", "losing", "minc", "bridge", "widdersh")
for src, outs in sorted(edges.items(), key=lambda kv: kv[0].lower()):
    low = src.lower()
    if not any(n in low for n in needles):
        continue
    if src[0] in "&*|\\/@+$":
        continue
    print(src[:110].replace("\n", " "))
    for d, dest in outs:
        print(f"    {d:12} {dest[:90].replace(chr(10), ' ')}")
