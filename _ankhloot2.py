import hunt_loop as h

print(h.plain(h.send("get all from corpse", timeout=20)))
print("---")
print(h.plain(h.send("bury corpse", timeout=20)))
print("DONE")
