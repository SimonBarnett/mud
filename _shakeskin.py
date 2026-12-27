import hunt_loop as h
print(h.plain(h.send("shake waterskin", timeout=20))[-600:], flush=True)
print("DONE", flush=True)
