"""Keep following a new street. Refuse a room we just left."""
import re, time, pathlib
import cmd1

ANSI = re.compile(r"\x1b\[[0-9;]*m")
LOG = pathlib.Path(r"D:\mud\play-console.txt")
ORDER = ["west","southwest","south","northwest","north","northeast","southeast","east"]
OPP = {"north":"south","south":"north","east":"west","west":"east",
       "northeast":"southwest","northwest":"southeast","southeast":"northwest","southwest":"northeast"}
SKIP = ("wizard","witch","watch","guard","priest","troll","mercenar","weapon master",
        "shopkeep","zombie","brat","child","bodyguard","duck","assassin")
OK = ("easy","fair fight","weaker","easier")
BAD = ("tougher","stronger","deadly","impossible","equal")

def raw():
    return ANSI.sub("", LOG.read_text(encoding="utf-8", errors="replace"))

def exits(chunk):
    ms = list(re.finditer(r"obvious exits?: ([^\.]+)", chunk, re.I))
    if not ms:
        return []
    bits = ms[-1].group(1).replace(" and ", ", ")
    return [p.strip().lower() for p in bits.split(",") if p.strip().lower() in OPP]

def sig(chunk):
    i = chunk.rfind("obvious exits")
    return re.sub(r"\s+", " ", chunk[max(0,i-180):i+80])[-140:]

def people(chunk):
    i = chunk.rfind("obvious exits")
    room = chunk[i:] if i >= 0 else chunk[-600:]
    out = []
    for m in re.finditer(r"^(A|An) (.+?) is (standing|fighting) here\.?$", room, re.M):
        name = m.group(2).strip()
        low = name.lower()
        if any(s in low for s in SKIP) or " and " in low or "," in name:
            continue
        out.append(name.split()[-1].lower())
    return out

def finish(who):
    eng = cmd1.one("kill " + who, 16, 2.0)
    if "cannot find any living" in eng.lower() and "hp:" not in eng.lower() and "you kill" not in eng.lower():
        return
    end = time.time() + 80
    seen = -1
    n = 0
    while time.time() < end:
        t = raw()
        mark = t.rfind("kill " + who)
        chunk = t[mark:] if mark >= 0 else t[-1400:]
        if "You kill" in chunk:
            print("KILL", who)
            cmd1.one("get all from corpse", 10, 1.4)
            cmd1.one("bury corpse", 8, 1.2)
            return
        gps = list(re.finditer(r"Gp:\s*(\d+)", chunk))
        if gps and n < 4 and gps[-1].start() > seen and int(gps[-1].group(1)) >= 64:
            cmd = ("slash " if n % 2 == 0 else "bash ") + who + (" with short sword" if n % 2 == 0 else " with mace")
            n += 1
            seen = 10**9
            got = cmd1.one(cmd, 12, 1.8)
            seen = 0
            if "You kill" in got or "can't muster" in got.lower() or "not fighting" in got.lower() or "Cannot find" in got:
                if "You kill" in raw()[-700:]:
                    print("KILL", who)
                    cmd1.one("get all from corpse", 10, 1.4)
                    cmd1.one("bury corpse", 8, 1.2)
                return
            continue
        time.sleep(2)

recent = []
last = "southwest"
kills = 0
for i in range(18):
    here = raw()[-1600:]
    ex = exits(here)
    recent.append(sig(here))
    recent = recent[-8:]
    choices = [d for d in ORDER if d in ex and d != OPP.get(last)]
    if not choices:
        choices = [d for d in ORDER if d in ex]
    if not choices:
        print("STUCK", ex)
        break
    step = choices[0]
    ch = cmd1.one(step, 14, 1.4)
    if "obvious exits" not in ch:
        print("BAD", step)
        break
    if sig(ch) in recent[:-1]:
        # bounced into a room we just had; try the other exit once
        alt = [d for d in choices if d != step]
        if alt:
            print("BOUNCE", step)
            ch = cmd1.one(alt[0], 14, 1.4)
            step = alt[0]
    ex2 = exits(ch)
    ppl = people(ch)
    print("STEP", step, ex2, ppl)
    last = step
    for who in ppl:
        c = cmd1.one("consider " + who, 10, 1.3)
        low = c.lower()
        if any(b in low for b in BAD) or not any(o in low for o in OK):
            print("SKIP", who)
            continue
        print("TAKE", who)
        finish(who)
        kills += 1
        break
print("END", kills)
