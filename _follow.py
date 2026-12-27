import hunt_loop as h

for cmd in ("follow death", "follow binky"):
    text = h.plain(h.send(cmd, timeout=20))
    print(text[-800:], flush=True)
    if "follow" in text.lower() and "what?" not in text.lower() and "cannot" not in text.lower():
        break
print("DONE", flush=True)
