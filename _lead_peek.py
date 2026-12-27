import hunt_loop as h

for cmd in ("look southeast", "look south", "look east", "look"):
    print(h.plain(h.send(cmd, timeout=20)))
    print("---")
print("DONE")
