import time
import cmd1

def send(line, pause=2.8):
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    deadline = time.time() + 16
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(pause)
            t = cmd1.tail()
            i = t.rfind(">> '" + line + "'")
            chunk = t[i:] if i >= 0 else t[-600:]
            print(chunk[-400:])
            return chunk
        time.sleep(0.15)
    print("TIMEOUT", line)
    return ""

for n in range(5):
    t = cmd1.tail()
    if "You kill" in t[-2000:]:
        print("DEAD")
        break
    time.sleep(6)
    chunk = send("punch brat")
    if "You kill" in chunk or "You kill" in cmd1.tail()[-1500:]:
        print("DEAD")
        break
send("look at corpse")
