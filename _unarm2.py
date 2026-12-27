import time
import cmd1

cmds = ["punch pallid brat", "kick pallid brat", "punch pallid brat", "kick pallid brat"]

def send(line):
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    deadline = time.time() + 16
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(2.4)
            t = cmd1.tail()
            i = t.rfind(">> '" + line + "'")
            chunk = t[i:] if i >= 0 else t[-350:]
            print(chunk[-220:])
            return chunk
        time.sleep(0.15)
    print("TIMEOUT", line)
    return ""

for line in cmds:
    if "You kill" in cmd1.tail()[-1500:]:
        print("DEAD")
        break
    time.sleep(8)
    chunk = send(line)
    if "You kill" in chunk or "You kill" in cmd1.tail()[-1000:]:
        print("DEAD")
        break
print(cmd1.tail()[-180:])
