"""From the Filigree shop to Robert Hatchett. Street-kill loners. Do not move in a fight."""
import re, time, pathlib
import cmd1
ANSI = re.compile(r"\x1b\[[0-9;]*m")
LOG = pathlib.Path(r"D:\mud\play-console.txt")
OPP = {"north":"south","south":"north","east":"west","west":"east",
       "northeast":"southwest","northwest":"southeast","southeast":"northwest","southwest":"northeast"}
ORDER = ["east","northeast","southeast","north","northwest","south","southwest","west"]
SKIP = ("wizard","witch","watch","guard","priest","troll","mercenar","weapon master",
        "assassin","brat","child","lawyer","urchin","gnoll","shopkeep")

def raw():
    return ANSI.sub("", LOG.read_text(encoding="utf-8", errors="replace"))

def exits(chunk):
    ms = list(re.finditer(r"obvious exits?: ([^\.]+)", chunk, re.I|re.S))
    if not ms:
        return []
    bits = re.sub(r"\s+", " ", ms[-1].group(1)).replace(" and ", ", ")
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

def hatchett(c):
    return "hatchett" in c.lower() or "robert" in c.lower() and "desk" in c.lower()

def finish(who):
    eng = cmd1.one("kill " + who, 12, 1.5)
    if "cannot find any living" in eng.lower() and "you kill" not in eng.lower() and "hp:" not in eng.lower():
        return
    end = time.time() + 50
    seen = -1
    n = 0
    while time.time() < end:
        t = raw()
        chunk = t[t.rfind("kill " + who):] if ("kill " + who) in t else t[-900:]
        if "You kill" in chunk:
            print("KILL", who)
            cmd1.one("get all from corpse", 8, 1.1)
            cmd1.one("bury corpse", 8, 1.0)
            return
        gps = list(re.finditer(r"Gp:\s*(\d+)", chunk))
        if gps and n < 2 and gps[-1].start() > seen and int(gps[-1].group(1)) >= 64:
            cmd = ("slash " if n % 2 == 0 else "bash ") + who + (" with short sword" if n % 2 == 0 else " with mace")
            n += 1
            seen = 10**9
            got = cmd1.one(cmd, 10, 1.4)
            seen = 0
            if "You kill" in got or "Cannot find" in got or "not fighting" in got.lower() or "can't muster" in got.lower():
                if "You kill" in raw()[-500:]:
                    print("KILL", who)
                    cmd1.one("get all from corpse", 8, 1.1)
                    cmd1.one("bury corpse", 8, 1.0)
                return
            continue
        time.sleep(1.8)

# leave the shop
cmd1.one("north", 12, 1.3)
print("OUT")
last = "south"
for i in range(24):
    here = raw()[-1600:]
    if hatchett(here):
        print("HATCHETT")
        break
    ex = exits(here)
    low = here.lower()
    # palace gate: southwest opens HQ. Do not take post office or fools.
    if "post office" in low or "fools" in low:
        banned = {"southwest", "west"}
    else:
        banned = set()
    if set(ex) == {"southeast", "southwest"} and "post office" not in low and "fools" not in low:
        step = "southwest"
    else:
        opts = [d for d in ORDER if d in ex and d != OPP.get(last) and d not in banned]
        if not opts:
            print("STUCK", ex)
            break
        step = opts[0]
    ch = cmd1.one(step, 14, 1.3)
    ex2 = exits(ch)
    if len(ex2) <= 1 and "obvious exit" in ch.lower() and not hatchett(ch):
        if ex2:
            cmd1.one(ex2[0], 10, 1.1)
        print("SHOP", step)
        continue
    print("STEP", step, ex2, people(ch))
    last = step
    if hatchett(ch):
        print("HATCHETT")
        break
    for who in people(ch):
        c = cmd1.one("consider " + who, 10, 1.2)
        cl = c.lower()
        if any(b in cl for b in ("tougher","equal","stronger","deadly")) or not any(k in cl for k in ("easy","weaker","easier","fair fight")):
            print("SKIP", who)
            continue
        print("TAKE", who)
        finish(who)
        break
print("END")
