import hunt_loop as h

print(h.plain(h.send("enter stall", timeout=20)))
print("---LIST---")
print(h.plain(h.send("list", timeout=20)))
print("---MONEY---")
print(h.plain(h.send("money", timeout=15)))
