import route_graph as g
keys = (
    "onion", "mincing", "contract", "bridge", "widdershin", "zephir",
    "green", "leather", "cwlyd", "tent", "scabbard", "limping",
    "losing", "sartorn", "quaint", "general store", "second-hand",
    "second hand", "hubward",
)
have = g.names()
for name in have:
    low = name.lower()
    if any(k in low for k in keys):
        if name[0] in "&*|\\/@+$" or "queued" in low or "exclaims" in low or "yells" in low:
            continue
        print(name[:200])
        print("---")
