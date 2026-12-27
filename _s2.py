import cmd1

def go(m):
    t = cmd1.one(m, 14, 2.0)
    print(m, " ".join(t.split())[-220:])
    return t

go("west")
for i in range(16):
    t = go("south")
    low = t.lower()
    if "you open" in low:
        go("north")
        print("DOOR")
        break
    if "peasant parade" in low or "widdershins" in low or "fools" in low:
        print("HERE")
        break
    if "doesn't work" in low or "what?" in low:
        print("STUCK")
        break
