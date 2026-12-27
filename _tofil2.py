"""South toward the Filigree shop. Fight lone easy targets. Do not move while fighting."""
import re, time, pathlib
import cmd1

ANSI = re.compile(r"\x1b\[[0-9;]*m")
LOG = pathlib.Path(r"D:\mud\play-console.txt")
OPP = {"north":"south","south":"north","east":"west","west":"east",
       "northeast":"southwest","northwest":"southeast","southeast":"northwest","southwest":"northeast"}
ORDER = ["south","southeast","southwest","east","west","northeast","northwest","north"]
SKIP = ("wizard","witch","watch","guard","priest","troll","mercenar","weapon master",
        "shopkeep","zombie","brat","child","bodyguard","duck","assassin","thief","lawyer","uneliwen")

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

def fighting(chunk):
    tail = chunk[-900:]
    k = tail.rfind("You kill")
    h = tail.rfind("Hp:")
    p = tail.rfind("You prepare")
    if k >= 0 and k > h and k > p:
        return False
    return h >= 0 or p >= 0

def finish(who):
    eng = cmd1.one("kill " + who, 14, 1.8)
    low = eng.lower()
    if "cannot find any living" in low and "hp:" not in low and "you kill" not in low and "prepare" not in low:
        print("MISS", who)
        return
    end = time.time() + 70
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
        if gps and n < 3 and gps[-1].start() > seen and int(gps[-1].group(1)) >= 64 and "can't muster" not in chunk[-300:].lower():
            cmd = ("slash " if n % 2 == 0 else "bash ") + who + (" with short sword" if n % 2 == 0 else " with mace")
            n += 1
            seen = 10**9
            got = cmd1.one(cmd, 12, 1.6)
            seen = 0
            if "You kill" in got:
                print("KILL", who)
                cmd1.one("get all from corpse", 10, 1.3)
                cmd1.one("bury corpse", 8, 1.2)
                return
            if "not fighting" in got.lower() or "Cannot find" in got or "can't muster" in got.lower():
                if "You kill" in raw()[-700:]:
                    print("KILL", who)
                    cmd1.one("get all from corpse", 10, 1.3)
                    cmd1.one("bury corpse", 8, 1.2)
                return
            continue
        time.sleep(2)
    print("STAY", who)

def at_shop(chunk):
    c = chunk.lower()
    return "queen shelox" in c or "cured head" in c

last = "west"
for i in range(28):
    here = raw()[-1600:]
    if fighting(here):
        print("NOMOVE")
        time.sleep(2)
        continue
    if at_shop(here):
        print("SHELOX")
        if "south" in exits(here):
            ch = cmd1.one("south", 14, 1.5)
            print("IN", "one" if re.search(r"one obvious exit", ch, re.I) else exits(ch))
        break
    ex = exits(here)
    if len(ex) == 1:
        cmd1.one(ex[0], 12, 1.2)
        print("LEFT", ex[0])
        last = OPP.get(ex[0], last)
        continue
    # outside the Drum: go east, never north into the pub
    if "mended drum" in here.lower() and "east" in ex:
        step = "east"
    else:
        opts = [d for d in ORDER if d in ex and d != OPP.get(last)]
        if not opts:
            print("STUCK", ex)
            break
        step = opts[0]
        if step == "north" and "mended drum" in here.lower():
            opts = [d for d in opts if d != "north"]
            if not opts:
                print("DRUM")
                break
            step = opts[0]
    ch = cmd1.one(step, 14, 1.4)
    if "obvious exit" not in ch.lower():
        print("BAD", step)
        break
    if len(exits(ch)) == 1 and not at_shop(ch):
        back = exits(ch)[0]
        cmd1.one(back, 12, 1.2)
        print("SHOP", step)
        continue
    print("STEP", step, exits(ch), people(ch))
    last = step
    if at_shop(ch):
        print("SHELOX")
        if "south" in exits(ch):
            inn = cmd1.one("south", 14, 1.5)
            print("IN", exits(inn) or "one")
        break
    for who in people(ch):
        c = cmd1.one("consider " + who, 10, 1.2)
        low = c.lower()
        if any(b in low for b in ("tougher","stronger","deadly","equal")) or not any(k in low for k in ("easy","fair fight","weaker","easier")):
            print("SKIP", who)
            continue
        print("TAKE", who)
        finish(who)
        break
print("WALKEND")
