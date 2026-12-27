import cmd1, re, time

SKIP = ("wizard", "troll", "priest", "watch", "shopkeep", "guard", "assassin",
        "witch", "sentry", "bacchus", "hatchett", "golem", "mercenary", "brat",
        "mother", "child", "nanna", "zombie", "warrior", "master", "dwarf")
OPP = {"north": "south", "south": "north", "east": "west", "west": "east",
       "northeast": "southwest", "southwest": "northeast",
       "northwest": "southeast", "southeast": "northwest"}
ORDER = ("west", "southwest", "northwest", "south", "north", "southeast", "northeast", "east")

def step(line, timeout=30, pause=1.3):
    return cmd1.one(line, timeout=timeout, pause=pause) or ""

def flat(c):
    return " ".join((c or "").split())

def exits_of(c):
    m = re.search(r"obvious exits?: ([^.]+)", flat(c), re.I)
    if not m:
        return []
    raw = m.group(1).lower().replace(" and ", ",")
    return [p.strip() for p in raw.split(",") if p.strip() and "journey" not in p]

def people(c):
    m = re.search(r"((?:A|An) [^.]{0,70}?) (is|are) standing here", flat(c))
    if not m:
        return None, False
    return m.group(1), m.group(2) == "is"

def gp_of(c):
    vals = [int(x) for x in re.findall(r"Gp: (\d+)", c)]
    return vals[-1] if vals else 80

def fight(who):
    c = step("kill " + who, 24, 1.5)
    print("KILL", flat(c)[-140:])
    if "You prepare" not in c and "You kill" not in c:
        print("NOENGAGE")
        return "ok"
    seq = ["slash " + who + " with short sword", "bash " + who + " with mace"]
    i = 0
    for _ in range(8):
        if "You kill" in c:
            break
        if gp_of(c) < 45:
            print("WAITGP", gp_of(c))
            time.sleep(6)
            c = cmd1.tail()[-1500:]
            continue
        c = step(seq[i % 2], 28, 1.4)
        i += 1
        print("DO", flat(c)[-130:])
        if "You kill" in c:
            break
    if "You kill" not in c:
        # let the round finish without another special
        for _ in range(6):
            time.sleep(4)
            c = cmd1.tail()[-1200:]
            if "You kill" in c:
                break
    if "You kill" not in c:
        print("STILL")
        return "stop"
    print("LOOT", flat(step("get all from corpse", 16, 0.9))[-150:])
    step("bury corpse", 16, 0.9)
    print("KILLED", who)
    return "kill"

here = step("look", 16, 1.0)
came = None
kills = 0
for n in range(12):
    print("ROOM", n, flat(here)[-130:])
    low = here.lower()
    if any(s in low for s in ("the shades", "mended drum", "octarine")):
        print("BAD")
        break
    who, lone = people(here)
    if who and lone and not any(s in who.lower() for s in SKIP):
        tid = re.sub(r"^(a|an) ", "", who.lower()).split()[-1]
        c = flat(step("consider " + tid, 16, 1.0))
        print("CON", tid, c[-100:])
        cl = c.lower()
        if any(w in cl for w in ("tougher", "stronger", "don't even")):
            print("PASS")
        elif any(w in cl for w in ("easy", "fair", "weaker", "easier")):
            result = fight(tid)
            if result == "stop":
                break
            if result == "kill":
                kills += 1
                if kills >= 3:
                    break
        else:
            print("UNSURE")
    elif who:
        print("SKIP", who)
    ex = exits_of(here)
    d = None
    for cand in ORDER:
        if cand in ex and cand != came:
            d = cand
            break
    if not d:
        print("STUCK", ex)
        break
    nxt = step(d, 18, 1.1)
    if any(s in nxt for s in ("What?", "Try something else", "That doesn't work")):
        print("FAIL", d)
        break
    came = OPP.get(d)
    here = nxt
print("KILLS", kills)
