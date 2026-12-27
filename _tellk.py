import hunt_loop as h
msg = "tell kasper Could you please resurrect me? Ghost on Attic Bee Street, my corpse is here."
print(h.plain(h.send(msg, timeout=20))[-1000:], flush=True)
print("DONE", flush=True)
