import hunt_loop as h

print(h.plain(h.send("look", timeout=20)))
print("---")
print(h.plain(h.send("score", timeout=20)))
print("DONE")
