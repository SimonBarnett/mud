import hunt_loop as h

print(h.send("cost adventuring.perception to 50", timeout=20)[-600:])
print(h.send("cost adventuring.direction to 50", timeout=20)[-600:])
