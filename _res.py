import hunt_loop as h
msg = "talker Can someone please resurrect me? Ghost on Attic Bee Street, corpse is here."
print(h.plain(h.send(msg, timeout=20))[-1200:], flush=True)
print("DONE", flush=True)
