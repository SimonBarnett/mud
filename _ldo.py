"""Define ldo as the saddlebag check and restore lcnt."""
import hunt_loop as h

print(h.plain(h.send("alias ldo check dobin saddlebags", timeout=20)))
print("---")
print(h.plain(h.send("alias lcnt open containers;inv;look containers;close containers", timeout=20)))
print("---LDO---")
print(h.plain(h.send("alias ldo", timeout=20)))
print("---LCNT---")
print(h.plain(h.send("alias lcnt", timeout=20)))
print("---RUN---")
print(h.plain(h.send("ldo", timeout=20)))
print("DONE", flush=True)
