import cmd1
for c in ["put torch in backpack", "get knobbly mace from backpack", "hold mace in left hand", "get short sword from backpack", "hold short sword in right hand", "i"]:
    t = cmd1.one(c, 14, 1.5)
    print("==", c)
    print(t[-350:])
