import route_graph as g
keys = (
    "hatchett", "headquarters", "leather", "broken moon", "sator", "emporium",
    "hopper", "euphrasy", "esoteric", "zephir", "hubward", "widdershin",
    "sartorn", "onion", "mincing", "contract", "new bridge", "filigree",
    "quaint", "green",
)
have = g.names()
print("TOTAL", len(have))
for name in have:
    low = name.lower()
    if any(k in low for k in keys):
        print(name[:170])
