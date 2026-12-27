import hunt_loop as h

for cmd in ("backward", "northwest", "look"):
    print(h.plain(h.send(cmd, timeout=25)))
    print("---")
print("DONE")
