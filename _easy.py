import cmd1

for n in range(10):
    chunk = cmd1.one("east", 25, 1.4)
    flat = " ".join(chunk.split())
    print(n, flat[-240:])
    low = flat.lower()
    if "filigree" in low or "what?" in low or "doesn't work" in low:
        print("MARK")
        break
