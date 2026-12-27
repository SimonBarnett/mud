import hunt_loop as h

text = h.send("list", timeout=25)
print("---LIST---", flush=True)
print(text[-5000:], flush=True)
print("DONE", flush=True)
