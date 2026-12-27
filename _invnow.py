"""Show current inventory and burden."""
import hunt_loop as h

print(h.plain(h.send("inv", timeout=20))[-1200:])
