import hunt_loop as h

text = h.send("drop 2nd breeches", timeout=20)
print(h.plain(text)[-700:], flush=True)
print("DONE", flush=True)
