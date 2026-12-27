import hunt_loop as h

text = h.send("put elbow-length black leather gloves in backpack", timeout=20)
print(h.plain(text)[-800:], flush=True)
print("DONE", flush=True)
