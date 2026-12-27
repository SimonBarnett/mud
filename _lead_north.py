import hunt_loop as h

for cmd in ("look north", "look northeast", "look northwest", "look west"):
    print(h.plain(h.send(cmd, timeout=20)))
    print("---")
print("DONE")
