import cmd1
print("back", " ".join(cmd1.one("south",14,1.6).split())[-80:])
for i in range(12):
    t = cmd1.one("east", 14, 1.8)
    flat = " ".join(t.split())
    print(i, flat[-190:])
    low = flat.lower()
    if "what?" in low or "doesn" in low or "plaza" in low or "upper broadway" in low or "the maul" in low:
        print("STOP")
        break
