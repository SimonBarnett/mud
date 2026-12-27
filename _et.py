import re, time
import cmd1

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
            time.sleep(2.1)
            t = cmd1.tail()
            i = t.rfind(">> '" + line + "'")
            return t[i:] if i >= 0 else t[-1100:]
        time.sleep(0.12)
    return "TIMEOUT"

chunk = cmd1.tail()
chunk = chunk[chunk.rfind(">> '"):]
for n in range(12):
    low = " ".join(chunk.split()).lower()
    if "ettercap" in low:
        print("FOUND")
        print(chunk[-700:])
        break
    opts = exits_of(chunk)
    if "south" not in opts:
        print("NOSOUTH", opts)
        print(chunk[-400:])
        break
    chunk = send("south")
    print(n, " ".join(chunk.split())[-200:])
else:
    print("CAP")
    print(chunk[-400:])
