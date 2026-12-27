import hunt_loop as h

print(h.plain(h.send("inv", timeout=20)))
print("---")
print(h.plain(h.send("l bp", timeout=20)))
print("DONE")
