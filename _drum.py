import cmd1

for n in range(6):
    chunk = cmd1.one("west", 25, 1.3)
    flat = " ".join(chunk.split())
    print(n, flat[-200:])
    low = flat.lower()
    if "mended drum" in low or "what?" in low:
        print("MARK")
        break
