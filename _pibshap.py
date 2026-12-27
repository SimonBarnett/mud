import hunt_loop as h

print(h.send("pib shrapnel", timeout=20)[-400:])
print(h.send("look in backpack", timeout=25)[-450:])
print(h.send("inv", timeout=25)[-500:])
