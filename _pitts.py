import cmd1

for n in range(8):
    chunk = cmd1.one("southeast", 25, 1.4)
    flat = " ".join(chunk.split())
    print(n, flat[-220:])
    low = flat.lower()
    if "scours" in low:
        print("SCOURS")
        break
    if "what?" in low or "doesn't work" in low or "southeast" not in low:
        print("STOP")
        break
