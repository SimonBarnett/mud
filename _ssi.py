import hunt_loop as h

for cmd in ("skills", "score", "inv"):
    print("CMD", cmd, flush=True)
    print(h.plain(h.send(cmd, timeout=25))[-2200:], flush=True)
print("DONE", flush=True)
