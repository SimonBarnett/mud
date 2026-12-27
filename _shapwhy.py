import hunt_loop as h

print(h.send("alias pib", timeout=15)[-300:])
print(h.send("nickname shrapnel", timeout=15)[-500:])
print(h.send("put shrapnel in backpack", timeout=20)[-400:])
print(h.send("inv", timeout=25)[-350:])
print(h.send("look in backpack", timeout=25)[-350:])
