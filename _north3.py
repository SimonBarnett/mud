import cmd1, re

def flat(t):
    return re.sub(r"\s+", " ", t)

for _ in range(8):
    chunk = cmd1.one("north", 22, 2.2)
    f = flat(chunk)
    if "What?" in chunk or "Try something" in chunk:
        print("FAIL", f[-200:])
        break
    m = re.search(r"obvious exits?: ([^.]+)", f)
    ex = m.group(1) if m else "?"
    hit = "Filigree" in f or "Mended Drum" in f
    print("EX", ex, "HIT" if hit else "")
    if hit and m and ("east" in ex or "west" in ex):
        print(f[-400:])
        break
