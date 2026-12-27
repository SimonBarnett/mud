"""West only. The move is the look. Never step back east."""
import re, time, pathlib
import cmd1

ANSI = re.compile(r"\x1b\[[0-9;]*m")
LOG = pathlib.Path(r"D:\mud\play-console.txt")
SKIP = ("wizard","witch","watchman","guard","priest","troll","mercenar","weapon master",
        "shopkeep","zombie","brat","child","bodyguard","duck","assassin")
OK = ("easy", "fair fight", "weaker", "easier")
BAD = ("tougher", "stronger", "deadly", "impossible", "equal")
GP_NEED = 64

def raw():
    return ANSI.sub("", LOG.read_text(encoding="utf-8", errors="replace"))

def exits(chunk):
    ms = list(re.finditer(r"obvious exits?: ([^\.]+)", chunk, re.I))
    if not ms:
        return []
    raws = ms[-1].group(1).replace(" and ", ", ")
    return [p.strip().lower() for p in raws.split(",") if p.strip().lower() in
            ("north","south","east","west","northeast","northwest","southeast","southwest")]

def people(chunk):
    i = chunk.rfind("obvious exits")
    room = chunk[i:] if i >= 0 else chunk[-700:]
    out = []
    for m in re.finditer(r"^(A|An) (.+?) is (standing|fighting) here\.?$", room, re.M):
        name = m.group(2).strip()
        low = name.lower()
        if any(s in low for s in SKIP) or " and " in low or "," in name:
            continue
        out.append(name.split()[-1].lower())
    return out

def ok(chunk):
    low = chunk.lower()
    return any(o in low for o in OK) and not any(b in low for b in BAD)

def finish(who):
    eng = cmd1.one("kill " + who, 16, 2.0)
    if "cannot find any living" in eng.lower() and "hp:" not in eng.lower() and "you kill" not in eng.lower():
        print("NOENGAGE", who)
        return
    end = time.time() + 90
    last = -1
    n = 0
    while time.time() < end:
        t = raw()
        mark = t.rfind("kill " + who)
        chunk = t[mark:] if mark >= 0 else t[-1500:]
        if "You kill" in chunk:
            print("KILL", who)
            cmd1.one("get all from corpse", 12, 1.6)
            cmd1.one("bury corpse", 10, 1.4)
            return
        gps = list(re.finditer(r"Gp:\s*(\d+)", chunk))
        if gps and n < 5 and gps[-1].start() > last:
            g = int(gps[-1].group(1))
            if g >= GP_NEED:
                cmd = ("slash " if n % 2 == 0 else "bash ") + who + (" with short sword" if n % 2 == 0 else " with mace")
                n += 1
                last = 10**9
                got = cmd1.one(cmd, 14, 2.0)
                last = len(chunk)
                if "You kill" in got:
                    print("KILL", who)
                    cmd1.one("get all from corpse", 12, 1.6)
                    cmd1.one("bury corpse", 10, 1.4)
                    return
                if "can't muster" in got.lower() or "not fighting" in got.lower() or "Cannot find" in got:
                    if "You kill" in raw()[-600:]:
                        cmd1.one("get all from corpse", 12, 1.6)
                        cmd1.one("bury corpse", 10, 1.4)
                    return
                continue
        time.sleep(2)
    print("STAY", who)

for i in range(14):
    ch = cmd1.one("west", 16, 1.8)
    ex = exits(ch)
    ppl = people(ch)
    print("WEST", i, ex, ppl)
    if "obvious exits" not in ch:
        print("NOROOM")
        break
    if "west" not in ex and "Washer" not in ch and "turnstile" not in ch:
        # still try to note where we are
        print("NOWEST")
        break
    for who in ppl:
        c = cmd1.one("consider " + who, 12, 1.5)
        if ok(c):
            print("TAKE", who)
            finish(who)
            break
        print("SKIP", who)
    if "west" not in exits(ch) and "west" not in exits(raw()[-1500:]):
        print("NOWEST")
        break
print("STOPPED")
