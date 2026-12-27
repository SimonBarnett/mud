import cmd1, re

def flat(t):
    return re.sub(r"\s+", " ", t)

for _ in range(8):
    chunk = cmd1.one("east", 22, 2.2)
    f = flat(chunk)
    if "What?" in chunk or "Try something" in chunk or "doesn't work" in chunk:
        print("FAIL", f[-280:])
        break
    m = re.search(r"obvious exits?: ([^.]+)", f)
    ex = m.group(1) if m else "?"
    print("EX", ex)
    if "Upper Broadway" in f or "northwest" in ex and "Palace" in f:
        print(f[-480:])
        if "Upper Broadway" in f:
            break
