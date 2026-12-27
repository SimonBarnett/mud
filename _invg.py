import hunt_loop as h

text = h.send("inv", timeout=20)
print(text[-2000:], flush=True)
print("DONE", flush=True)
