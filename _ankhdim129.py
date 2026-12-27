import route_graph

edges = route_graph.graph()
print("nodes", len(edges))
hits = [name for name in edges if "phedre" in name.lower() or "west end" in name.lower() or "salis" in name.lower() or "maudlin" in name.lower()]
print("hits", len(hits))
for name in hits[:40]:
    print(name, "->", edges[name][:8])
