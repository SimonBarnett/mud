import hunt_loop as h
for cmd in ("tell juppie No, thanks.", "tell juppie Thank you."):
    print("CMD", cmd, flush=True)
    print(h.plain(h.send(cmd, timeout=20))[-500:], flush=True)
print("DONE", flush=True)
