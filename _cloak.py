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
            time.sleep(2.2)
            t = cmd1.tail()
            i = t.rfind(">> '" + line + "'")
            return t[i:] if i >= 0 else t[-1400:]
        time.sleep(0.15)
    return "TIMEOUT"

def show(n, line, chunk):
    print(n, line, " ".join(chunk.split())[-220:])

chunk = cmd1.tail()
i = chunk.rfind("There are")
chunk = chunk[max(0, i - 400):]

# HQ to southeast end of Widdershins
for step in ["northeast", "southeast", "southwest"]:
    chunk = send(step)
    show(step, step, chunk)

# west/northwest/north until the post office junction, then southwest onto God
for n in range(14):
    low = " ".join(chunk.split()).lower()
    if "post office" in low and "southwest" in exits_of(chunk):
        print("AT POST")
        break
    opts = exits_of(chunk)
    choice = next((d for d in ["west", "northwest", "north", "southeast"] if d in opts), None)
    if not choice:
        print("NO", opts)
        break
    chunk = send(choice)
    show(n, choice, chunk)
    if "doesn't work" in chunk.lower() or "what?" in chunk.lower():
        print("BAD")
        break
else:
    print("CAP1")

chunk = send("southwest")
show("god", "southwest", chunk)

# west along God until Short Street is an exit direction we are standing on
for n in range(18):
    low = " ".join(chunk.split()).lower()
    opts = exits_of(chunk)
    if "short street" in low and ("south" in opts or "north" in opts) and "god" in low:
        print("AT SHORT", opts)
        print(chunk[-500:])
        break
    choice = next((d for d in ["west", "northwest", "southwest"] if d in opts), None)
    if not choice:
        print("NOGOD", opts)
        print(chunk[-400:])
        break
    chunk = send(choice)
    show(n, choice, chunk)
else:
    print("CAP2")
    print(chunk[-400:])
