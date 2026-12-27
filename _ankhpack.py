import hunt_loop as h

h.pack_carried()
print(h.plain(h.send("inv", timeout=20)))
print("DONE")
