import cmd1, re

def flat(t):
    return re.sub(r"\s+", " ", t)

for _ in range(8):
    chunk = cmd1.one("east", 22, 2.2)
    f = flat(chunk)
    print("---")
    if "Shelox" in f or "General" in f or "Zorgle" in f:
        print(f[-500:])
        break
    if "What?" in chunk or "Try something" in chunk or "Assassin" in f:
        print(f[-350:])
        break
    m = re.search(r"obvious exits?: [^.]+", f)
    print(m.group(0) if m else f[-160:])
