import hunt_loop as h
print(h.plain(h.send("look in backpack", timeout=20))[-1500:], flush=True)
print("DONE", flush=True)
