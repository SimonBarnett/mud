import time
import cmd1
line = "quit"
b = cmd1.log.stat().st_size
cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
deadline = time.time() + 25
while time.time() < deadline:
    if cmd1.log.stat().st_size > b + 2:
        time.sleep(5)
        t = cmd1.tail()
        i = t.rfind("quit")
        print(t[i:][-2000:] if i >= 0 else t[-2000:])
        raise SystemExit(0)
    time.sleep(0.2)
print("TIMEOUT")
print(cmd1.tail()[-600:])
