import cmd1, re

def flat(t):
    return re.sub(r"\s+", " ", t)

for _ in range(12):
    chunk = cmd1.one("west", 18, 2.0)
    f = flat(chunk)
    if "What?" in chunk or "Try something" in chunk or "doesn't work" in chunk:
        print("FAIL", f[-250:])
        break
    m = re.search(r"obvious exits?: ([^.]+)", f)
    print("EX", m.group(1) if m else "?")
    if "Short Street" in f:
        print(f[-400:])
        break
