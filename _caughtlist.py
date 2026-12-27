import hunt_loop as h

text = h.plain(h.send("list", timeout=25))
print(text[-1800:])
print("---ARMOUR---")
text = h.plain(h.send("list armour, shields and scabbards", timeout=25))
print(text[-2200:])
