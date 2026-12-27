import cmd1, re

SKIP = ("wizard", "troll", "priest", "watch", "shopkeep", "guard", "assassin",
        "witch", "sentry", "bacchus", "hatchett", "golem", "mercenary", "brat",
        "mother", "child", "nanna", "zombie", "warrior", "master", "dwarf")
OPP = {"north": "south", "south": "north", "east": "west", "west": "east",
       "northeast": "southwest", "southwest": "northeast",
       "northwest": "southeast", "southeast": "northwest"}
ORDER = ("west", "northwest", "southwest", "north", "south", "east", "northeast", "southeast")

def step(line, timeout=32, pause=1.2):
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

def fight(who):
    c = step("kill " + who, 26, 1.4)
    print("KILL", flat(c)[-150:])
    if "You prepare" not in c and "You kill" not in c:
        print("NOENGAGE")
        return "ok"
    seq = ["slash " + who + " with short sword", "bash " + who + " with mace",
           "stab " + who + " with short sword"]
    for i in range(9):
        if "You kill" in c:
            break
        c = step(seq[i % 3], 32, 1.3)
        print(i, flat(c)[-140:])
        if "You kill" in c or ("Cannot find any living" in c and "You prepare" not in c):
            break
        hm = re.search(r"Hp: (\d+)", c)
        if hm and int(hm.group(1)) < 400:
            print("HURT")
            return "stop"
    if "You kill" not in c:
        print("STILL")
        return "stop"
    print("LOOT", flat(step("get all from corpse", 16, 0.9))[-160:])
    step("bury corpse", 16, 0.9)
    print("KILLED", who)
    return "kill"

here = step("look", 16, 1.0)
came = None
kills = 0
for n in range(16):
    print("ROOM", n, flat(here)[-140:])
    low = here.lower()
    if any(s in low for s in ("the shades", "mended drum", "octarine", "you are in the library")):
        print("TURN")
        if came and came in exits_of(here):
            here = step(came, 18, 1.0)
            came = None
            continue
        break
    who, lone = people(here)
    if who and lone and not any(s in who.lower() for s in SKIP):
        tid = re.sub(r"^(a|an) ", "", who.lower()).split()[-1]
        c = flat(step("consider " + tid, 16, 1.0))
        print("CON", tid, c[-110:])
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
