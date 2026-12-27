import hunt_loop as h

print(h.plain(h.send("list rare", timeout=25))[-1800:])
print("---WEAPONS---")
print(h.plain(h.send("list weapons", timeout=25))[-1200:])
