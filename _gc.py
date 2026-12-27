import time
import cmd1

cmds = [
    "slash brat with chisel",
    "stab brat with chisel",
    "feint brat",
    "slash brat with chisel",
    "stab brat with chisel",
]

def send(line):
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    deadline = time.time() + 18
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(3.0)
            t = cmd1.tail()
            i = t.rfind(">> '" + line + "'")
            chunk = t[i:] if i >= 0 else t[-500:]
            print(chunk[-300:])
            return chunk
        time.sleep(0.15)
    print("TIMEOUT", line)
    return ""

for line in cmds:
    if "You kill" in cmd1.tail()[-2000:]:
        print("DEAD")
        break
    time.sleep(5)
    chunk = send(line)
    low = chunk.lower()
    if "you kill" in low or "cannot find" in low:
        print("DONE")
        break
    if "can't muster" in low:
        print("LOW GP")
        time.sleep(8)
print(cmd1.tail()[-250:])
