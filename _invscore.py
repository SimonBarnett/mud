import hunt_loop as h

h.send("inv", timeout=20)
h.send("score", timeout=20)
print("DONE", flush=True)
