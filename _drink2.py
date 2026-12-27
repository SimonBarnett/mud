import hunt_loop as h

chunk = h.send("drink from turquoise bottle in backpack", timeout=20)
low = chunk.lower()
if "try something else" in low or "what?" in low or "cannot" in low or "don't" in low:
    h.send("get turquoise bottle from backpack", timeout=15)
    chunk = h.send("drink from turquoise bottle", timeout=15)
    h.send("put turquoise bottle in backpack", timeout=15)
print(chunk[-600:])
