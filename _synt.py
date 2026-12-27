import hunt_loop as h
print(h.plain(h.send("syntax talker", timeout=20))[-2000:], flush=True)
print("DONE", flush=True)
