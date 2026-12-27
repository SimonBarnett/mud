import time
import cmd1

def send(line):
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    deadline = time.time() + 20
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(2.0)
            t = cmd1.tail()
            i = t.rfind(">> '" + line + "'")
            print((t[i:] if i >= 0 else t[-800:])[-450:])
            return
        time.sleep(0.2)
    print("TIMEOUT", line)

for line in (
    "unhold torch",
    "get lightable torch from backpack",
    "hold torch",
    "light torch",
    "look",
):
    send(line)
