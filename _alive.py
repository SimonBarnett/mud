import hunt_loop as h

print("LOOK", flush=True)
print(h.plain(h.send("look", timeout=25))[-1600:], flush=True)
print("SCORE", flush=True)
print(h.plain(h.send("score", timeout=20))[-900:], flush=True)
print("DONE", flush=True)
