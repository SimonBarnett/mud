import cmd1
for i in range(6):
    t = cmd1.one("north", 14, 1.8)
    flat = " ".join(t.split())
    print(i, flat[-240:])
    low = flat.lower()
    if "small gods" in low or "mended drum" in low and "door" in low:
        print("STOP")
        break
