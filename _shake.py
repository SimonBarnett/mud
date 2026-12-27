import hunt_loop as h
print(h.plain(h.send("shake bottle", timeout=20))[-800:], flush=True)
print("DONE", flush=True)
