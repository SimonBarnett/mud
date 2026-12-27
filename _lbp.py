"""Bury the leftover corpse before the hunt resume."""
import hunt_loop as h

print(h.plain(h.send("bury all", timeout=25))[-240:])
