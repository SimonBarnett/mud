import route_graph
have = route_graph.names()
keys = ("attic bee", "hexual", "potion", "witches' guild", "welcome soap")
for name in have:
    low = name.lower()
    if any(k in low for k in keys):
        print(name[:160])
print("COUNT", len(have))
