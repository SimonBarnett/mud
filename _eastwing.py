import cmd1, re

def flat(chunk):
    return chunk.replace("\n", " ")

def exits(text):
    m = re.search(r"obvious exits?: ([^.]+)", flat(text))
    if not m:
        return []
    raw = m.group(1).replace(" and ", ", ")
    return [p.strip() for p in raw.split(",") if p.strip()]

chunk = ""
for _ in range(8):
    chunk = cmd1.one("east", 25, 3.0)
    f = flat(chunk).lower()
    print("EXITS", exits(chunk))
    if "florette" in f or "bunny" in f or "garden" in f:
        print(chunk[-1200:])
        break
    if "east" not in exits(chunk):
        print(chunk[-900:])
        break
