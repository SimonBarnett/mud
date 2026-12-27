import time
import cmd1

def send(line):
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    deadline = time.time() + 16
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(2.6)
            t = cmd1.tail()
            i = max(t.rfind(">> '" + line + "'"), t.rfind("pallid brat"))
            print(t[i:][-450:] if i >= 0 else t[-450:])
            return t
        time.sleep(0.15)
    print("TIMEOUT")
    return cmd1.tail()

for n in range(8):
    t = cmd1.tail()
    low = t[-1200:].lower()
    if "you kill the pallid" in low or "you kill the brat" in low:
        print("DEAD")
        break
    if "mother" in low or "father" in low or "mum arrives" in low or "dad arrives" in low:
        print("PARENT IN LOG")
        print(t[-400:])
        break
    time.sleep(3)
    send("punch brat")
print("---")
send("look at corpse")
