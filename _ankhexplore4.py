import hunt_loop as h

print(h.plain(h.send("north", timeout=20)))
print("---LOOK NW---")
print(h.plain(h.send("look northwest", timeout=20)))
print("---LOOK S---")
print(h.plain(h.send("look south", timeout=20)))
