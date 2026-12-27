import cmd1, re

def flat(t):
    return re.sub(r"\s+", " ", t)

for _ in range(12):
    chunk = cmd1.one("west", 25, 2.5)
    f = flat(chunk)
    print("WEST", f[f.find("There are"):f.find("There are")+80] if "There are" in f else "??")
    if "Attic Bee" in f or "Mended Drum" in f:
        print(f[-450:])
        break
    if "What?" in chunk or "Try something" in chunk:
        print("FAIL", f[-300:])
        break
