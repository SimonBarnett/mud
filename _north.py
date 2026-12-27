import cmd1, re

def flat(t):
    return re.sub(r"\s+", " ", t)

for _ in range(10):
    chunk = cmd1.one("north", 22, 2.5)
    f = flat(chunk)
    print("---")
    if "Mended Drum" in f or "Filigree" in f:
        print(f[-500:])
        break
    if "What?" in chunk or "Try something" in chunk or "doesn't work" in chunk:
        print("FAIL", f[-300:])
        break
    m = re.search(r"obvious exits?: [^.]+", f)
    print(m.group(0) if m else f[-180:])
