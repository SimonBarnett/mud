import hunt_loop as h

for cmd in ("remove gloves", "sell gloves"):
    text = h.send(cmd, timeout=20)
    print(text[-700:], flush=True)
print("DONE", flush=True)
