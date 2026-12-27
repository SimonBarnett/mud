import pathlib, re, subprocess, sys, time
R = pathlib.Path(r"D:\mud")
log = R / "play-console.txt"
ANSI = re.compile(r"\x1b\[[0-9;]*m")

def here():
    return ANSI.sub("", log.read_text(encoding="utf-8", errors="replace")[-2200:])

def cmd(line, timeout=40, pause=3.2):
    print("SEND", line, flush=True)
    subprocess.run([sys.executable, str(R / "cmd1.py"), line, str(timeout)], check=False)
    return here()

def exits(t):
    m = re.findall(r"obvious exits: ([^.]+)\.", t, re.I)
    if not m:
        return []
    raw = re.sub(r"\s+", " ", m[-1]).lower()
    return [p.strip() for p in re.split(r",\s*|\s+and\s+", raw) if p.strip()]

t = here()
if "celery appleseed" in t.lower() or "juice bar" in t.lower():
    cmd("north")

for _ in range(5):
    t = here()
    low = t.lower()
    if "accountant" in low and "standing" in low:
        break
    if "east" in exits(t):
        cmd("east")
    else:
        break

t = here()
if "accountant" in t.lower() and "standing" in t.lower():
    cmd("kill accountant", timeout=8, pause=1.5)
    for _ in range(120):
        if "you kill the accountant" in here().lower():
            print("DEAD", flush=True)
            break
        time.sleep(1)

if "dead body of an accountant" in here().lower() or "corpse" in here().lower():
    r = cmd("look at corpse")
    if "cannot find" not in r.lower():
        cmd("bury corpse")

for _ in range(4):
    t = here()
    if "four way intersection" in t.lower():
        break
    if "east" in exits(t):
        cmd("east")
    else:
        break

for _ in range(20):
    t = here()
    if "oaken doors" in t.lower():
        break
    if "east" in exits(t) and "street of small gods" in t.lower():
        cmd("east")
    else:
        break

if "oaken doors" in here().lower() and "south" in exits(here()):
    cmd("south")

for step in ("south", "south", "east", "east", "east", "east", "east", "south"):
    t = here()
    if "florette" in t.lower():
        break
    if step in exits(t):
        cmd(step)

if "florette" not in here().lower() and "herb" not in here().lower():
    print("NOT AT FLORETTE", flush=True)
    sys.exit(0)

for _ in range(12):
    r = cmd("gather carrot", pause=2.4)
    if re.search(r"you (get|pick|find).{0,40}carrot", r, re.I):
        break

for step in ("north", "northeast", "east"):
    t = here()
    if "florette" in t.lower():
        break
    if step in exits(t):
        cmd(step)

cmd("feed carrot to florette")
cmd("pet florette")
cmd("say Florette is a good girl!")
cmd("score", pause=4)
