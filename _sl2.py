import time
import cmd1

cmds = [
    "slash pallid brat with short sword",
    "feint pallid brat",
    "slash pallid brat with short sword",
    "kick pallid brat",
    "slash pallid brat with short sword",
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
            chunk = t[i:] if i >= 0 else t[-380:]
            print(chunk[-230:])
            return chunk
        time.sleep(0.15)
    print("TIMEOUT", line)
    return ""

for line in cmds:
    if "You kill" in cmd1.tail()[-1400:]:
        print("DEAD")
        break
    time.sleep(5)
    chunk = send(line)
    if "You kill" in chunk or "You kill" in cmd1.tail()[-1000:]:
        print("DEAD")
        break
print(cmd1.tail()[-160:])
