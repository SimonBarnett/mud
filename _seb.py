import cmd1, re

def flat(t):
    return re.sub(r"\s+", " ", t)

for _ in range(8):
    chunk = cmd1.one("southeast", 22, 2.2)
    f = flat(chunk)
    if "What?" in chunk or "Try something" in chunk or "doesn't work" in chunk:
        print("FAIL", f[-250:])
        break
    m = re.search(r"obvious exits?: ([^.]+)", f)
    ex = m.group(1) if m else "?"
    print("EX", ex)
    if "Upper Broadway" in f:
        print(f[-450:])
        break
