import hunt_loop as h

text = h.send("buy p", timeout=20)
print(text[-800:], flush=True)
print("DONE", flush=True)
