import hunt_loop as h

print(h.plain(h.send("northwest", timeout=20)))
print("---LOOK N---")
print(h.plain(h.send("look north", timeout=20)))
print("---LOOK SW---")
print(h.plain(h.send("look southwest", timeout=20)))
