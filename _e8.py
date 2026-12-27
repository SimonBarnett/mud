import cmd1
for i in range(8):
    t = cmd1.one("east", 14, 1.8)
    flat = " ".join(t.split())
    print(i, flat[-200:])
    low = flat.lower()
    if "what?" in low or "doesn" in low or "try something" in low:
        print("STOP")
        break
    if "plaza" in low and "distance" not in low and "towards" not in low:
        print("HERE")
        break
