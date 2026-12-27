import re, time
import cmd1

prefer = ["south", "southeast", "east", "northeast"]

def exits_of(text):
    flat = " ".join(text.split())
    m = re.search(r"obvious exits?: ([^.]+)\.", flat, re.I)
    if not m:
        return []
    parts = m.group(1).replace(" and ", ",")
    return [p.strip() for p in parts.split(",") if p.strip()]

def send(line):
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    deadline = time.time() + 16
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(2.6)
            t = cmd1.tail()
            i = t.rfind(">> '" + line + "'")
            return t[i:] if i >= 0 else t[-900:]
        time.sleep(0.15)
    return "TIMEOUT"

chunk = cmd1.tail()[-1200:]
print("start")

for n in range(28):
    low = chunk.lower()
    if "scabbard" in low or "sartorn" in low or "the onion gate is" in low or "limping gate" in low:
        print("FOUND", n)
        print(chunk[-500:])
        break
    opts = exits_of(chunk)
    choice = next((d for d in prefer if d in opts), None)
    if not choice:
        print("NO EXIT", opts)
        print(chunk[-400:])
        break
    chunk = send(choice)
    print(n, choice, " ".join(chunk.split())[-180:])
    if "what?" in chunk.lower() or "doesn't work" in chunk.lower() or "try something else" in chunk.lower():
        print("BAD MOVE")
        break
else:
    print("STOP CAP")
    print(chunk[-400:])
