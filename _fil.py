import cmd1

for n in range(8):
    chunk = cmd1.one("east", 25, 1.4)
    flat = " ".join(chunk.split())
    print(n, flat[-260:])
    low = flat.lower()
    if "shelox" in low or "drum" in low or "general" in low or "what?" in low:
        print("MARK")
        break
