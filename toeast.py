import cmd1, re

def flat(t):
    return re.sub(r"\s+", " ", t)

for _ in range(6):
    chunk = cmd1.one("east", 16, 2.0)
    f = flat(chunk)
    print("---")
    if "Shelox" in f:
        print("SHOP STREET")
        break
    if "What?" in chunk or "Assassin" in f:
        print(f[-250:])
        break
