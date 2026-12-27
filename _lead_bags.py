import hunt_loop as h

print(h.plain(h.send("open bp", timeout=15)))
print(h.plain(h.send("l in bp", timeout=20)))
print("--- satchel ---")
print(h.plain(h.send("l in sa", timeout=20)))
print("--- pouch ---")
print(h.plain(h.send("l in pouch", timeout=20)))
print("DONE")
