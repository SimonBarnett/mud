import hunt_loop as h
print(h.plain(h.send("list", timeout=25))[-1800:], flush=True)
print("DONE", flush=True)
