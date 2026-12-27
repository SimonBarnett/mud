import hunt_loop as h

print(h.plain(h.send("look", timeout=20)))
print("---")
print(h.plain(h.send("l dobin", timeout=20)))
print("DONE")
