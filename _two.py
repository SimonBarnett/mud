import time
import cmd1

def send(line):
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    deadline = time.time() + 16
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(1.6)
            t = cmd1.tail()
            i = t.rfind(">> '" + line + "'")
            chunk = t[i:] if i >= 0 else t[-450:]
            print(chunk[-260:])
            return chunk
        time.sleep(0.15)
    print("TIMEOUT", line)
    return ""

send("list")
send("buy short sword")
send("buy short sword")
send("hold short sword in right hand")
send("hold short sword in left hand")
send("i")
