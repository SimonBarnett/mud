import re, time, pathlib
import cmd1
ANSI = re.compile(r"\x1b\[[0-9;]*m")
LOG = pathlib.Path(r"D:\mud\play-console.txt")
OPP = {"north":"south","south":"north","east":"west","west":"east",
       "northeast":"southwest","northwest":"southeast","southeast":"northwest","southwest":"northeast"}
SKIP = ("wizard","witch","watch","guard","priest","troll","mercenar","weapon master","assassin","brat","gnoll")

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

def finish(who):
    eng = cmd1.one("kill " + who, 12, 1.4)
    if "cannot find any living" in eng.lower() and "you kill" not in eng.lower() and "hp:" not in eng.lower():
        return
    end = time.time() + 45
    seen = -1
    n = 0
    while time.time() < end:
        t = raw()
        chunk = t[t.rfind("kill " + who):]
        if "You kill" in chunk:
            print("KILL", who)
            cmd1.one("bury corpse", 8, 1.0)
            return
        gps = list(re.finditer(r"Gp:\s*(\d+)", chunk))
        if gps and n < 2 and gps[-1].start() > seen and int(gps[-1].group(1)) >= 64:
            cmd = ("slash " if n % 2 == 0 else "bash ") + who + (" with short sword" if n % 2 == 0 else " with mace")
            n += 1
            seen = 10**9
            got = cmd1.one(cmd, 10, 1.3)
            seen = 0
            if "You kill" in got or "Cannot find" in got or "not fighting" in got.lower() or "can't muster" in got.lower():
                if "You kill" in raw()[-400:]:
                    print("KILL", who)
                    cmd1.one("bury corpse", 8, 1.0)
                return
            continue
        time.sleep(1.6)

last = "southwest"
ch = ""
for i in range(14):
    if not ch:
        step = "southeast"
    else:
        ex = exits(ch)
        low = ch.lower()
        if "hatchett" in low:
            print("HATCHETT")
            break
        if "post office" in low or "fools' guild" in low or "fools guild" in low:
            ban = {"southwest", "west"}
        else:
            ban = set()
        if set(ex) == {"southeast", "southwest"}:
            step = "southwest"
        elif "northwest" in ex and "northeast" in ex and "southeast" in ex and "upper broadway" in low:
            step = "northwest"
        else:
            order = ["southeast", "east", "south", "northeast", "northwest", "north", "west", "southwest"]
            opts = [d for d in order if d in ex and d != OPP.get(last) and d not in ban]
            if not opts:
                print("STUCK", ex)
                break
            step = opts[0]
    ch = cmd1.one(step, 14, 1.3)
    if re.search(r"one obvious exit", ch, re.I):
        m = re.search(r"one obvious exit: (\w+)", re.sub(r"\s+", " ", ch), re.I)
        if m:
            ch = cmd1.one(m.group(1), 10, 1.1)
        print("LEFT")
        last = step
        continue
    print("STEP", step, exits(ch))
    last = step
    if "hatchett" in ch.lower():
        print("HATCHETT")
        break
    for who in people(ch):
        c = cmd1.one("consider " + who, 10, 1.1)
        cl = c.lower()
        if any(b in cl for b in ("tougher","equal","stronger","deadly")) or not any(k in cl for k in ("easy","weaker","easier","fair fight")):
            print("SKIP", who)
            continue
        print("TAKE", who)
        finish(who)
        ch = raw()[-800:]
        break
print("END")
