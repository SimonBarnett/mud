import hunt_loop as h

text = h.send("look in backpack", timeout=20)
print(h.plain(text)[-2500:], flush=True)
print("DONE", flush=True)
