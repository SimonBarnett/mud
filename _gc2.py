import time
import cmd1

cmds = ["feint pallid brat", "shove pallid brat", "trip pallid brat", "feint pallid brat"]

def send(line):
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    deadline = time.time() + 18
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(2.8)
            t = cmd1.tail()
            i = t.rfind(">> '" + line + "'")
            chunk = t[i:] if i >= 0 else t[-500:]
            print(chunk[-320:])
            return chunk
        time.sleep(0.15)
    print("TIMEOUT", line)
    return ""

for line in cmds:
    if "You kill" in cmd1.tail()[-1800:]:
        print("DEAD")
        break
    time.sleep(4)
    chunk = send(line)
    if "You kill" in chunk or "cannot find" in chunk.lower():
        print("STOP")
        break
print(cmd1.tail()[-220:])
