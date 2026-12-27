import hunt_loop as h

print(h.send("get ankh-morpork dollars from backpack", timeout=20)[-400:])
print(h.send("get ankh-morpork ten-dollars from backpack", timeout=20)[-400:])
print(h.send("pib shrapnel", timeout=20)[-400:])
print(h.send("look in backpack", timeout=25)[-500:])
print(h.send("inv", timeout=25)[-700:])
