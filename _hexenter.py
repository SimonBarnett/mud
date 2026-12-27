import hunt_loop as h

print("LOOK")
print(h.plain(h.send("look", timeout=20)))
print("---WEST---")
print(h.plain(h.send("look west", timeout=20)))
