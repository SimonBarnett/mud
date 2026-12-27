import re, sys, time
import cmd1

dirs = sys.argv[1].split(",")

def arrived(text):
    return "obvious exits" in text.lower()

for direction in dirs:
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(direction + "\n")
    deadline = time.time() + 22
    chunk = ""
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(3.2)
            t = cmd1.tail()
            i = t.rfind(">> '" + direction + "'")
            chunk = t[i:] if i >= 0 else t[-1600:]
            if arrived(chunk):
                break
            time.sleep(1.5)
            t = cmd1.tail()
            i = t.rfind(">> '" + direction + "'")
            chunk = t[i:] if i >= 0 else t[-1600:]
            break
        time.sleep(0.2)
    else:
        print("TIMEOUT", direction)
        raise SystemExit(1)
    print("---", direction)
    print(chunk[-650:])
    if not arrived(chunk):
        print("STOP")
        raise SystemExit(2)
print("ROUTE DONE")
