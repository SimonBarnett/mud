import hunt_loop as h

print(h.send("put all shrapnel in backpack", timeout=20)[-400:])
print(h.send("inv", timeout=25)[-280:])
print(h.send("look in backpack", timeout=25)[-280:])
