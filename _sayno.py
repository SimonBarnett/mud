import hunt_loop as h
print(h.plain(h.send("say no", timeout=20))[-1200:], flush=True)
print("DONE", flush=True)
