import re, time, cmd1

def exits_of(text):
    flat = " ".join(text.split())
    found = list(re.finditer(r"obvious exits?: ([^.]+)\.", flat, re.I))
    if not found:
        return []
    return [p.strip() for p in found[-1].group(1).replace(" and ", ",").split(",") if p.strip()]

def send(line):
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    deadline = time.time() + 16
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(2.0)
            t = cmd1.tail()
            i = t.rfind(">> '" + line + "'")
            return t[i:] if i >= 0 else t[-900:]
        time.sleep(0.12)
    return "TIMEOUT"

chunk = cmd1.one("look", 12, 1.0)
prefer = ["south", "southwest", "southeast", "west"]
for n in range(10):
    low = " ".join(chunk.split()).lower()
    if "street of small gods" in low or "short street" in low:
        print("FOUND")
        print(chunk[-450:])
        break
    opts = exits_of(chunk)
    choice = next((d for d in prefer if d in opts and d != "enter stall"), None)
    if not choice:
        print("NO", opts)
        print(chunk[-250:])
        break
    chunk = send(choice)
    print(n, choice, " ".join(chunk.split())[-140:])
    if "what?" in chunk.lower() or "you open" in chunk.lower():
        print("BAD")
        break
else:
    print("CAP")
    print(chunk[-350:])
