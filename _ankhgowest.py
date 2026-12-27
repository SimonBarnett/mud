import hunt_loop as h

print(h.plain(h.send("west", timeout=20)))
print("---LOOK SE---")
print(h.plain(h.send("look southeast", timeout=20)))
print("---LOOK N---")
print(h.plain(h.send("look north", timeout=20)))
