import cmd1, re

def room(chunk):
    i = chunk.rfind("obvious exits")
    return chunk[max(0, i - 1100):] if i >= 0 else chunk[-1100:]

def exits(text):
    m = re.search(r"obvious exits?: ([^.]+)", text.replace("\n", " "))
    if not m:
        return []
    raw = m.group(1).replace(" and ", ", ")
    return [p.strip() for p in raw.split(",") if p.strip()]

chunk = cmd1.tail()
for _ in range(12):
    r = room(chunk)
    if "oaken doors" in r.lower():
        print("AT DOORS")
        print(r[-700:])
        break
    ex = exits(r)
    step = None
    for d in ("east", "northeast", "southeast"):
        if d in ex:
            step = d
            break
    if not step:
        print("STOP", ex)
        print(r[-700:])
        break
    chunk = cmd1.one(step, 30, 3.5)
    print("---", step, exits(room(chunk)))
