import hunt_loop as h

print(h.plain(h.send("inv", timeout=20)))
print("---WEST---")
print(h.plain(h.send("open west door", timeout=15)))
print(h.plain(h.send("west", timeout=20)))
print(h.plain(h.send("look", timeout=20)))
print("DONE")
