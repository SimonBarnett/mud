import hunt_loop as h

print(h.plain(h.send("northwest", timeout=20)))
print("---LOOK NW---")
print(h.plain(h.send("look northwest", timeout=20)))
print("---LOOK E---")
print(h.plain(h.send("look east", timeout=20)))
