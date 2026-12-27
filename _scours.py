import cmd1

for n in range(8):
    chunk = cmd1.one("northeast", 25, 1.4)
    flat = " ".join(chunk.split())
    print(n, flat[-240:])
    low = flat.lower()
    if "cheap" in low or "treacle" in low or "what?" in low:
        print("MARK")
        break
