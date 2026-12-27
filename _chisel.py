import time
import cmd1

cmds = [
    "stab brat with chisel",
    "pierce brat with chisel",
    "slice brat with chisel",
    "stab brat with chisel",
    "pierce brat with chisel",
]

def send(line):
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    deadline = time.time() + 16
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(2.4)
            t = cmd1.tail()
            i = t.rfind(">> '" + line + "'")
            chunk = t[i:] if i >= 0 else t[-700:]
            print(chunk[-420:])
            return chunk
        time.sleep(0.15)
    print("TIMEOUT", line)
    return ""

for line in cmds:
    t = cmd1.tail()
    if "You kill" in t[-1800:]:
        print("DEAD")
        break
    time.sleep(4)
    chunk = send(line)
    if "You kill" in chunk or "You kill" in cmd1.tail()[-1500:]:
        print("DEAD")
        break
    if "not holding" in chunk.lower() or "cannot find" in chunk.lower():
        print("STOP")
        break
print("---")
print(cmd1.tail()[-350:])
