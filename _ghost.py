import hunt_loop as h

for cmd in ("inventory", "read book"):
    print("CMD", cmd, flush=True)
    print(h.plain(h.send(cmd, timeout=20))[-1200:], flush=True)
print("DONE", flush=True)
