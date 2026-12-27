"""Deposit the remaining penny if the bank accepts it, then return."""
import hunt_loop as h

print(h.plain(h.send("deposit 1 penny", timeout=25))[-240:])
print(h.plain(h.send("inv", timeout=25))[-220:])
for cmd in ("southwest", "northwest", "northwest", "southwest"):
    h.send(cmd, timeout=25)
print(h.plain(h.send("look", timeout=25))[-160:])
print("DONE deposit")
