import hunt_loop as h

print(h.plain(h.send("look", timeout=20)))
print("---DEST---")
print(h.plain(h.send("list destinations", timeout=20)))
print("---LANG---")
print(h.plain(h.send("language", timeout=15)))
