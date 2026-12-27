import hunt_loop as h
print(h.plain(h.send("tell juppie Thank you.", timeout=20))[-600:], flush=True)
print("DONE", flush=True)
