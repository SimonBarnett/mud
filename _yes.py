import hunt_loop as h

print(h.plain(h.send("say Yes.", timeout=20))[-1000:], flush=True)
print(h.plain(h.send("look", timeout=20))[-900:], flush=True)
print("DONE", flush=True)
