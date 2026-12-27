import hunt_loop as h

for cmd in ("southeast", "look", "east", "look", "list horses"):
    print(h.plain(h.send(cmd, timeout=25)))
    print("---")
print("DONE")
