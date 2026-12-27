import hunt_loop as h
print("WEAR", flush=True)
print(h.plain(h.send("wear all", timeout=25))[-2200:], flush=True)
print("INV", flush=True)
print(h.plain(h.send("inv", timeout=20))[-1600:], flush=True)
print("DONE", flush=True)
