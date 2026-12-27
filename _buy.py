import hunt_loop as h

for cmd in ("buy leather gloves", "buy leather breeches"):
    text = h.send(cmd, timeout=20)
    print(text[-800:], flush=True)
print("DONE", flush=True)
