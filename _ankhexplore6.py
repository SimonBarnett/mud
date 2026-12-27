import hunt_loop as h

print("---E---")
print(h.plain(h.send("look east", timeout=20)))
print("---NE---")
print(h.plain(h.send("look northeast", timeout=20)))
print("---SW---")
print(h.plain(h.send("look southwest", timeout=20)))
