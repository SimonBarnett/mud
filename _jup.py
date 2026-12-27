import hunt_loop as h
msg = "tell juppie Thank you. Yes please, Attic Bee Street, my corpse is here."
print(h.plain(h.send(msg, timeout=20))[-1200:], flush=True)
print("DONE", flush=True)
