import hunt_loop as h
print(h.plain(h.send("who pishe", timeout=25))[-2000:], flush=True)
print("DONE", flush=True)
