import hunt_loop as h
print(h.plain(h.send("look bottle", timeout=20))[-900:], flush=True)
print("DONE", flush=True)
