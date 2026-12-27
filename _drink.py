import hunt_loop as h

chunk = h.send("drink from bottle in backpack", timeout=20)
print(chunk[-800:])
