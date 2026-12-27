import time
import cmd1

def send(line):
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    deadline = time.time() + 16
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(1.4)
            t = cmd1.tail()
            i = t.rfind(">> '" + line + "'")
            chunk = t[i:] if i >= 0 else t[-500:]
            print(chunk[-280:])
            return chunk
        time.sleep(0.15)
    print("TIMEOUT", line)
    return ""

send("unhold mace")
send("unhold cutlass")
send("hold cutlass")
send("hold mace")
send("i")
