import hunt_loop as h
print(h.plain(h.send("tell godmother no", timeout=20))[-1000:], flush=True)
print("DONE", flush=True)
