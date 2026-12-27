import hunt_loop as h

for _ in range(8):
    text = h.plain(h.send("sip waterskin", timeout=15))
    print(text[-200:], flush=True)
    low = text.lower()
    if "you sip" not in low:
        print("STOP", flush=True)
        break
print("DONE", flush=True)
