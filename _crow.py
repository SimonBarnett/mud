import re, time, pathlib
import cmd1
LOG = pathlib.Path(r"D:\mud\play-console.txt")
ANSI = re.compile(r"\x1b\[[0-9;]*m")
def raw():
    return ANSI.sub("", LOG.read_text(encoding="utf-8", errors="replace"))
cmd1.one("kill crow", 14, 1.6)
end = time.time() + 55
seen = -1
n = 0
while time.time() < end:
    t = raw()
    mark = t.rfind("kill crow")
    chunk = t[mark:] if mark >= 0 else t[-1000:]
    if "You kill" in chunk:
        print("KILL")
        break
    gps = list(re.finditer(r"Gp:\s*(\d+)", chunk))
    if gps and n < 3 and gps[-1].start() > seen and int(gps[-1].group(1)) >= 64:
        cmd = "slash crow with short sword" if n % 2 == 0 else "bash crow with mace"
        n += 1
        seen = 10**9
        got = cmd1.one(cmd, 12, 1.5)
        seen = 0
        if "You kill" in got or "not fighting" in got.lower() or "Cannot find" in got or "can't muster" in got.lower():
            print("STOPSPEC")
            break
        continue
    time.sleep(2)
else:
    print("WAIT")
if "You kill" in raw()[-800:]:
    print(cmd1.one("get all from corpse", 10, 1.2)[-200:])
    print(cmd1.one("bury corpse", 8, 1.1)[-160:])
