import hunt_loop as h

chunk = h.send("sip waterskin", timeout=20)
low = chunk.lower()
if "closed" in low:
    h.send("open waterskin", timeout=20)
    h.send("sip waterskin", timeout=20)
print("DONE", flush=True)
