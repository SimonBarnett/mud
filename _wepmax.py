import hunt_loop as h

print(h.send("advance fighting.special.weapon to 300", timeout=30)[-900:])
print(h.send("skills fighting.special.weapon", timeout=20)[-400:])
print(h.send("score", timeout=20)[-280:])
print(h.send("inv", timeout=20)[-200:])
