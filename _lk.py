import cmd1
for m in ["north", "look"]:
    t = cmd1.one(m, 14, 1.6)
    print("==", m)
    print(" ".join(t.split())[-280:])
