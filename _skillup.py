import time
import cmd1

skills = [
    "fighting.defence.parrying",
    "fighting.special",
    "fighting.special.tactics",
    "adventuring.health",
]

def send(line, timeout=25):
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    pat = ">> '" + line + "'"
    deadline = time.time() + timeout
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(1.3)
            t = cmd1.tail()
            i = t.rfind(pat)
            chunk = t[i:] if i >= 0 else t[-1400:]
            print(chunk[-400:])
            return chunk
        time.sleep(0.2)
    print("TIMEOUT", line)
    return "TIMEOUT"

for skill in skills:
    for n in range(40):
        chunk = send("advance " + skill)
        low = chunk.lower()
        if "you advance" in low:
            continue
        print("STOP", skill)
        break
print("DONE")
