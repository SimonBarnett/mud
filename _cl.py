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
            return t[i:] if i >= 0 else t[-1200:]
        time.sleep(0.12)
    return "TIMEOUT"

chunk = cmd1.tail()
chunk = chunk[chunk.rfind(">> '"):]
for n in range(10):
    low = " ".join(chunk.split()).lower()
    if any(k in low for k in ("cloak", "clothing shop", "clothes shop", "haberdash")):
        print("FOUND")
        print(chunk[-700:])
        break
    opts = exits_of(chunk)
    choice = next((d for d in ["west", "northwest"] if d in opts), None)
    if not choice:
        print("NO", opts)
        print(chunk[-500:])
        break
    chunk = send(choice)
    flat = " ".join(chunk.split())
    print(n, choice, flat[-240:])
    if any(k in flat.lower() for k in ("sign", "shop", "door", "cloak")):
        print("---", flat[-500:])
else:
    print("CAP")
    print(chunk[-500:])
