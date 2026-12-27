import hunt_loop as h
print(h.plain(h.send("look", timeout=20))[-1400:], flush=True)
print("DONE", flush=True)
