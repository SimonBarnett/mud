"""Leave empty Hopper. Prefer south, then east. No shop, no reverse."""
import re, time, pathlib
import cmd1
ANSI = re.compile(r"\x1b\[[0-9;]*m")
LOG = pathlib.Path(r"D:\mud\play-console.txt")
OPP = {"north":"south","south":"north","east":"west","west":"east",
       "northeast":"southwest","northwest":"southeast","southeast":"northwest","southwest":"northeast"}
ORDER = ["south","southeast","east","southwest","northeast","north","west","northwest"]
SKIP = ("wizard","witch","watch","guard","priest","troll","mercenar","weapon master",
        "shopkeep","zombie","brat","child","bodyguard","duck","assassin","astieviel")

def raw():
    return ANSI.sub("", LOG.read_text(encoding="utf-8", errors="replace"))

def exits(chunk):
    ms = list(re.finditer(r"obvious exits?: ([^\.]+)", chunk, re.I))
    if not ms:
        return []
    bits = ms[-1].group(1).replace(" and ", ", ")
    return [p.strip().lower() for p in bits.split(",") if p.strip().lower() in OPP]

def people(chunk):
    i = chunk.rfind("obvious exit")
    room = chunk[i:] if i >= 0 else ""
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
    end = time.time() + 75
    seen = -1
    n = 0
    while time.time() < end:
        t = raw()
        mark = t.rfind("kill " + who)
        chunk = t[mark:] if mark >= 0 else t[-1200:]
        if "You kill" in chunk:
            print("KILL", who)
            cmd1.one("get all from corpse", 10, 1.3)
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
                    cmd1.one("get all from corpse", 10, 1.3)
                    cmd1.one("bury corpse", 8, 1.2)
                return
            continue
        time.sleep(2)

last = "northeast"
for i in range(12):
    ex = exits(raw()[-1500:])
    if len(ex) <= 1 and ex:
        cmd1.one(ex[0], 12, 1.2)
        print("LEFTSHOP")
        continue
    opts = [d for d in ORDER if d in ex and d != OPP.get(last)]
    if not opts:
        print("STUCK", ex)
        break
    step = opts[0]
    ch = cmd1.one(step, 14, 1.3)
    ex2 = exits(ch)
    if len(ex2) <= 1:
        if ex2:
            cmd1.one(ex2[0], 12, 1.2)
        print("SHOP", step)
        continue
    print("STEP", step, ex2, people(ch))
    last = step
    for who in people(ch):
        c = cmd1.one("consider " + who, 10, 1.2)
        low = c.lower()
        if any(b in low for b in ("tougher","stronger","deadly","equal")) or not any(k in low for k in ("easy","fair fight","weaker","easier")):
            print("SKIP", who)
            continue
        print("TAKE", who)
        finish(who)
        break
print("END")
