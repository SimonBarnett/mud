import re, time
import cmd1

# Walk back to the Vagabond papergirl and finish her without leaving the room.
BACK = ["south", "southwest", "south", "south", "south", "west"]

def strip(t):
    return re.sub(r"\x1b\[[0-9;]*m", "", t)

def exits(chunk):
    m = list(re.finditer(r"obvious exits?: ([^\.]+)", chunk, re.I))
    if not m:
        return []
    raw = m[-1].group(1).replace(" and ", ", ")
    out = []
    for p in raw.split(","):
        d = p.strip().lower()
        if d in ("north","south","east","west","northeast","northwest","southeast","southwest","up","down"):
            out.append(d)
    return out

def fighting(chunk):
    c = chunk.lower()
    if "you kill" in c:
        return False
    keys = ("hp:", "you prepare", "you are fighting", "punches at you", "thrust at", "slash", "dodges")
    # only the latest slice matters; a room with no combat lines is clear
    if "obvious exits" in c and "hp:" not in c and "you prepare" not in c:
        return False
    return any(k in c for k in ("hp:", "you prepare to attack", "you are still fighting"))

def gp_of(chunk):
    ms = list(re.finditer(r"Gp:\s*(\d+)", chunk))
    return int(ms[-1].group(1)) if ms else None

def tid(line):
    return line.strip().split()[-1].rstrip(".")

for step in BACK:
    ch = cmd1.one(step, 25, 2.5)
    if not ch:
        ch = cmd1.tail() if hasattr(cmd1, "tail") else ""
    if fighting(ch):
        print("IN FIGHT after", step)
        break
    ex = exits(ch)
    print("AT", step, ex)
    if re.search(r"papergirl", ch, re.I):
        print("FOUND")
        break
else:
    ch = cmd1.one("look", 20, 2.0)

# stay and finish whoever we are fighting, or the papergirl if present
who = "papergirl"
m = re.search(r"A papergirl is standing here", ch, re.I)
if not m and not fighting(ch):
    print("NO GIRL")
    print(ch[-600:])
    raise SystemExit(0)

print("ENGAGE", who)
eng = cmd1.one(f"kill {who}", 18, 2.0)
if "cannot find" in eng.lower() and "you kill" not in eng.lower() and "hp:" not in eng.lower():
    print("GONE")
    raise SystemExit(0)

# do not move. specials only while GP is known and high.
deadline = time.time() + 90
while time.time() < deadline:
    time.sleep(2.5)
    ch = cmd1.one("score", 12, 1.5) if False else ""
    # read log only: send nothing if the last kill line already landed
    t = cmd1.tail() if hasattr(cmd1, "tail") else ""
    # cmd1 has no tail; use a no-op by reading file
    break

# poll the log without moving, and only special when GP >= 50
import pathlib
log = pathlib.Path(r"D:\mud\play-console.txt")
ANSI = re.compile(r"\x1b\[[0-9;]*m")
seen = log.stat().st_size
end = time.time() + 80
specials = 0
while time.time() < end:
    t = ANSI.sub("", log.read_text(encoding="utf-8", errors="replace"))
    chunk = t[-1800:]
    if "You kill" in chunk[chunk.rfind("kill papergirl"):] or "You kill the papergirl" in chunk:
        print("DEAD")
        break
    if "Cannot find any living" in chunk[-400:] and "Hp:" not in chunk[-400:]:
        print("LEFT OR DEAD")
        break
    g = gp_of(chunk)
    if g is not None and g >= 70 and specials < 4 and "can't muster" not in chunk[-500:]:
        cmd = "slash papergirl with short sword" if specials % 2 == 0 else "bash papergirl with mace"
        specials += 1
        got = cmd1.one(cmd, 12, 2.0)
        if "You kill" in got:
            print("DEAD via", cmd)
            break
        if "not fighting" in got.lower() or "Cannot find" in got:
            print("NOT FIGHTING")
            break
        if "can't muster" in got.lower():
            print("LOW GP")
            specials = 99
        continue
    time.sleep(2.0)
else:
    print("STILL")

loot = cmd1.one("get all from corpse", 15, 2.0)
if "You kill" not in (loot + chunk) and "corpse" not in loot.lower():
    print("NO LOOT YET")
else:
    cmd1.one("bury corpse", 12, 2.0)
print("DONE")
