"""Check worn weapons after the underdock rat fight."""
import hunt_loop as h

print(h.plain(h.send("look scabbards", timeout=20)))
print("---")
print(h.plain(h.send("inv", timeout=20))[-1500:])
