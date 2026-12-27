import hunt_loop as h

print(h.plain(h.send("score", timeout=20)))
print("---")
print(h.plain(h.send("assess dobin needs", timeout=20)))
print("---")
print(h.plain(h.send("skills ad", timeout=20)))
print("DONE")
