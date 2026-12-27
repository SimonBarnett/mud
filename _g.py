import sys, time, cmd1
line = sys.argv[1]
b = cmd1.log.stat().st_size
cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
pat = ">> '" + line + "'"
deadline = time.time() + 25
while time.time() < deadline:
    if cmd1.log.stat().st_size > b + 2:
        time.sleep(2.4)
        t = cmd1.tail()
        i = t.rfind(pat)
        chunk = t[i:] if i >= 0 else t[-1800:]
        print(chunk[-1100:])
        raise SystemExit(0)
    time.sleep(0.2)
print("TIMEOUT")
print(cmd1.tail()[-700:])
