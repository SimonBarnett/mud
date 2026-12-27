import cmd1, re

SKIP = ("wizard", "troll", "priest", "watch", "shopkeep", "guard", "assassin",
        "witch", "sentry", "bacchus", "hatchett", "golem", "mercenary", "brat",
        "mother", "child", "nanna", "zombie", "warrior", "master", "dwarf")
OPP = {"north": "south", "south": "north", "east": "west", "west": "east",
       "northeast": "southwest", "southwest": "northeast",
       "northwest": "southeast", "southeast": "northwest"}
ORDER = ("northeast", "north", "east", "southeast", "south", "northwest", "west", "southwest")

def step(line, timeout=35, pause=1.3):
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

def target_id(name):
    words = re.sub(r"^(a|an) ", "", name.lower()).split()
    return words[-1]

def fight(who):
    c = step("kill " + who, 28, 1.5)
    print("KILL", flat(c)[-160:])
    if "Cannot find" in c and "You prepare" not in c and "You kill" not in c:
        print("GONE")
        return "ok"
    seq = ["slash " + who + " with short sword",
           "bash " + who + " with mace",
           "stab " + who + " with short sword"]
    for i in range(10):
        if "You kill" in c:
            break
        c = step(seq[i % 3], 34, 1.4)
        print(i, flat(c)[-150:])
        if "You kill" in c or "Cannot find any living" in c:
            break
        hm = re.search(r"Hp: (\d+)", c)
        if hm and int(hm.group(1)) < 400:
            print("HURT")
            return "stop"
    if "You kill" not in c:
        print("STILL")
        return "stop"
    print("LOOT", flat(step("get all from corpse", 18, 1.0))[-180:])
    step("bury corpse", 16, 0.9)
    print("KILLED", who)
    return "kill"

here = step("look", 18, 1.0)
came = None
kills = 0
for n in range(18):
    print("ROOM", n, flat(here)[-150:])
    low = here.lower()
    if any(s in low for s in ("the shades", "mended drum", "blood alley")):
        print("BAD")
        break
    who, lone = people(here)
    if who and lone and not any(s in who.lower() for s in SKIP):
        tid = target_id(who)
        c = flat(step("consider " + tid, 18, 1.0))
        print("CON", c[-120:])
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
                    print("ENOUGH")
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
    nxt = step(d, 20, 1.1)
    if any(s in nxt for s in ("What?", "Try something else", "That doesn't work")):
        print("FAIL", d)
        break
    came = OPP.get(d)
    here = nxt
print("KILLS", kills)
