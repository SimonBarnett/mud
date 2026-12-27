import hunt_loop as h
print(h.plain(h.send("tell kasper Thank you.", timeout=20))[-500:], flush=True)
print("DONE", flush=True)
