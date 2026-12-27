import route_graph as g

edges = g.graph()
BAN = ("sartorn", "armoury", "shop", "store", "bank", "emporium", "juice", "nose stall", "clothes shop", "market square")

def keep(name: str) -> bool:
    low = name.lower()
    if any(b in low for b in BAN):
        return False
    return True

start = "Kicklebury Street at the Goose Gate corner"
# directed DFS only along kept nodes
adj = {}
for src, hops in edges.items():
    if not keep(src):
        continue
    for direction, dest in hops:
        if keep(dest) and dest != src:
            adj.setdefault(src, []).append((direction, dest))

seen = {start}
steps = []
BACK = {"north":"south","south":"north","east":"west","west":"east",
        "northeast":"southwest","southwest":"northeast",
        "northwest":"southeast","southeast":"northwest"}

def walk(node):
    for direction, dest in adj.get(node, []):
        if dest in seen:
            continue
        # only follow the south side, not back north into the circuit
        steps.append((direction, dest))
        seen.add(dest)
        walk(dest)
        steps.append((BACK.get(direction, "?"), node))

walk(start)
endles = [n for n in seen if "endless" in n.lower()]
print("STEPS", len(steps), "ROOMS", len(seen))
print("ENDLESS", len(endles))
for n in sorted(endles):
    print(" ", n[:90])
print("HAS_LIMPING", any("limping" in n.lower() for n in seen))
print("HAS_TENTH", any("tenth egg street" in n.lower() for n in seen))
# separate lowercase endless component size
low_nodes = [n for n in edges if n.lower().startswith("endless street")]
print("LOWER_ENDLESS_NAMES", len(low_nodes))
