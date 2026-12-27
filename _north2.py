import cmd1, re

def flat(t):
    return re.sub(r"\s+", " ", t)

for _ in range(6):
    chunk = cmd1.one("north", 22, 2.5)
    f = flat(chunk)
    m = re.search(r"obvious exits?: ([^.]+)", f)
    ex = m.group(1) if m else "?"
    print("EX", ex)
    if "What?" in chunk or "Try something" in chunk:
        print("FAIL")
        break
    if m and ("east" in m.group(1) or "west" in m.group(1)):
        print(f[-450:])
        break
