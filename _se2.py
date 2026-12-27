import re, time, cmd1

def exits_of(text):
    flat = " ".join(text.split())
    m = None
    for m in re.finditer(r"obvious exits?: ([^.]+)\.", flat, re.I):
        pass
    if not m:
        return []
    return [p.strip() for p in m.group(1).replace(" and ", ",").split(",") if p.strip()]

def send(line):
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    deadline = time.time() + 16
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(2.0)
            t = cmd1.tail()
            i = t.rfind(">> '" + line + "'")
            return t[i:] if i >= 0 else t[-1000:]
        time.sleep(0.12)
    return "TIMEOUT"

chunk = cmd1.tail()
chunk = chunk[chunk.rfind(">> '"):]
for n in range(8):
    low = " ".join(chunk.split()).lower()
    if "short street" in low:
        print("FOUND")
        print(chunk[-500:])
        break
    opts = exits_of(chunk)
    choice = "southeast" if "southeast" in opts else ("east" if "east" in opts else None)
    if not choice:
        print("NO", opts)
        break
    chunk = send(choice)
    print(n, choice, " ".join(chunk.split())[-160:])
