import hunt_loop as h

print(h.send("put all ten-pence in backpack", timeout=20)[-400:])
print(h.send("inv", timeout=25)[-250:])
print(h.send("look in backpack", timeout=25)[-250:])
