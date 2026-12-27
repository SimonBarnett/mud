import route_graph

start = "Phedre Road runs along the northern bank of the Cut"
# Try a few destination phrases.
for dest in (
    "intersection, though fairly typical",
    "Maudlin Bridge",
    "King's Bridge leads south",
    "Scoone Avenue",
    "quaint store on Filigree",
):
    try:
        path = route_graph.shortest(start, dest)
    except Exception as exc:
        print("ERR", dest, type(exc).__name__, exc)
        continue
    print("DEST", dest, "PATH", None if path is None else len(path))
    if path:
        print(" ", path[:30])
