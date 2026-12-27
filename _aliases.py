import hunt_loop as h

for name in ("Maintain", "unburden", "smithy", "leather", "sharpen"):
    print(h.send("alias " + name, timeout=15)[-500:])
    print("---")
