import time
import cmd1

cmds = [
    "punch pallid brat",
    "kick pallid brat",
    "shove pallid brat",
    "trip pallid brat",
    "feint pallid brat",
    "punch pallid brat",
    "kick pallid brat",
    "shove pallid brat",
]

def send(line):
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    deadline = time.time() + 16
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(2.5)
            t = cmd1.tail()
            i = t.rfind(">> '" + line + "'")
            chunk = t[i:] if i >= 0 else t[-400:]
            print(chunk[-240:])
            return chunk
        time.sleep(0.15)
    print("TIMEOUT", line)
    return ""

for line in cmds:
    recent = cmd1.tail()[-1600:]
    if "You kill" in recent:
        print("DEAD")
        break
    time.sleep(4)
    chunk = send(line)
    if "You kill" in chunk or "You kill" in cmd1.tail()[-1200:]:
        print("DEAD")
        break
    if "Cannot find \"pallid" in chunk or "not fighting" in chunk.lower():
        print("GONE")
        break
print(cmd1.tail()[-200:])
