import hunt_loop as h
for name in ("large pearlescent white bottle", "large light lilac bottle"):
    print(h.plain(h.send(f"put {name} in backpack"))[-200:])
