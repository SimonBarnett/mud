import hunt_loop as h

print(h.plain(h.send("sh", timeout=20)))
print("---")
print(h.plain(h.send("loot", timeout=30)))
print("---")
print(h.plain(h.send("look", timeout=20)))
print("DONE")
