import hunt_loop as h

text = h.send("buy ej", timeout=25)
print(h.plain(text), flush=True)
print("DONE", flush=True)
