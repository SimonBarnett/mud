import cmd1
for i in range(6):
    t = cmd1.one("north", 14, 1.8)
    flat = " ".join(t.split())
    print(i, flat[-240:])
    low = flat.lower()
    if "what?" in low or "doesn" in low or "try something" in low or "plaza" in low or "stall" in low or "cloak" in low:
        print("STOP")
        break
