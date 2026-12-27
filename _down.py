import time
import cmd1

cmds = ["shove pallid brat", "trip pallid brat", "kick pallid brat", "shove pallid brat", "trip pallid brat"]

def send(line):
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    deadline = time.time() + 16
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(2.6)
            t = cmd1.tail()
            i = t.rfind(">> '" + line + "'")
            chunk = t[i:] if i >= 0 else t[-450:]
            print(chunk[-280:])
            return chunk
        time.sleep(0.15)
    print("TIMEOUT", line)
    return ""

for line in cmds:
    if "You kill" in cmd1.tail()[-1600:]:
        print("DEAD")
        break
    time.sleep(4)
    chunk = send(line)
    if "You kill" in chunk or "You kill" in cmd1.tail()[-1200:]:
        print("DEAD")
        break
send("get iron mace from corpse")
