import hunt_loop as h
print(h.plain(h.send("talker channels", timeout=25))[-2200:], flush=True)
print("DONE", flush=True)
