import hunt_loop as h

text = h.send("wear waterskin", timeout=20)
print(h.plain(text), flush=True)
print("DONE", flush=True)
