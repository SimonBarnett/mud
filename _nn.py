import cmd1
t = cmd1.one("east", 14, 1.8)
print("east", " ".join(t.split())[-180:])
for i in range(8):
    t = cmd1.one("north", 14, 1.8)
    flat = " ".join(t.split())
    print(i, flat[-200:])
    low = flat.lower()
    if "small gods" in low or "what?" in low or "doesn" in low:
        print("STOP")
        break
