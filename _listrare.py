import hunt_loop as h

text = h.send("list rare bits", timeout=25)
print(h.plain(text), flush=True)
print("DONE", flush=True)
