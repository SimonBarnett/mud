import hunt_loop as h

for cmd in ("wear gloves", "wear breeches"):
    text = h.send(cmd, timeout=20)
    print(text[-600:], flush=True)
print("DONE", flush=True)
