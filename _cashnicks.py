"""Print forex cash nicknames."""
import hunt_loop as h

for name in ("cashbp", "cashla", "cashep", "cashdj", "cashsl", "casham"):
    print(h.plain(h.send("nickname " + name, timeout=20))[-250:])
    print("---")
