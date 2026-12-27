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
            time.sleep(1.9)
            t = cmd1.tail()
            i = t.rfind(">> '" + line + "'")
            return t[i:] if i >= 0 else t[-650:]
        time.sleep(0.12)
    return "TIMEOUT"

chunk = cmd1.one("look", 10, 0.8)
for n in range(12):
    low = " ".join(chunk.split()).lower()
    if "elm street" in low and "the pitts" in low and "junction" in low:
        print("ELM")
        print(chunk[-400:])
        break
    opts = exits_of(chunk)
    choice = next((d for d in ["northwest", "north", "west"] if d in opts), None)
    if not choice:
        print("NO", opts)
        print(chunk[-200:])
        break
    chunk = send(choice)
    print(n, choice, " ".join(chunk.split())[-100:])
    if "you open" in chunk.lower():
        print("DOOR")
        break
else:
    print("CAP")
    print(chunk[-250:])
