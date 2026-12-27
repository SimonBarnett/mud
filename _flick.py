import hunt_loop as h

text = h.send("flick ring", timeout=20)
print(h.plain(text)[-800:], flush=True)
print("DONE", flush=True)
