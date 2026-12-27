import hunt_loop as h
print(h.plain(h.send("wear all", timeout=25))[-1600:], flush=True)
print("DONE", flush=True)
