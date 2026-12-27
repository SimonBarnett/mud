import hunt_loop as h

print(h.plain(h.send("west", timeout=20)))
print("---LOOK---")
print(h.plain(h.send("look", timeout=20)))
