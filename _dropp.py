import hunt_loop as h
print(h.plain(h.send("drop pumpkins", timeout=20))[-500:], flush=True)
print("DONE", flush=True)
