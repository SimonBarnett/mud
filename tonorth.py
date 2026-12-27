import cmd1, re

def flat(t):
    return re.sub(r"\s+", " ", t)

for _ in range(14):
    chunk = cmd1.one("north", 18, 2.0)
    f = flat(chunk)
    if "What?" in chunk or "Try something" in chunk or "doesn't work" in chunk:
        print("FAIL", f[-220:])
        break
    m = re.search(r"obvious exits?: ([^.]+)", f)
    ex = m.group(1) if m else "?"
    print("EX", ex)
    if "Mended Drum" in f and m and "east" in ex and "west" in ex:
        print(f[-350:])
        break
