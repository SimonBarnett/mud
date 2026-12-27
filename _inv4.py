import hunt_loop as h
print(h.plain(h.send("inv", timeout=20))[-1400:], flush=True)
print("DONE", flush=True)
