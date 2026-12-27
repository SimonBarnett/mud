import hunt_loop as h

text = h.send("get elbow-length black leather gloves from backpack", timeout=20)
print(text[-900:], flush=True)
print("DONE", flush=True)
