import time
import cmd1
line = "skills"
b = cmd1.log.stat().st_size
cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
pat = ">> '" + line + "'"
deadline = time.time() + 30
while time.time() < deadline:
    if cmd1.log.stat().st_size > b + 2:
        time.sleep(3.5)
        t = cmd1.tail()
        i = t.rfind(pat)
        chunk = t[i:] if i >= 0 else t[-8000:]
        print(chunk[-7000:])
        raise SystemExit(0)
    time.sleep(0.2)
print("TIMEOUT")
print(cmd1.tail()[-800:])
