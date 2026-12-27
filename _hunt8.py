import cmd1, re, time

SKIP = ("wizard", "troll", "priest", "watch", "shopkeep", "guard", "assassin",
        "witch", "sentry", "mercenary", "brat", "mother", "child", "zombie",
        "warrior", "master", "dwarf", "hatchett")
OPP = {"north": "south", "south": "north", "east": "west", "west": "east",
       "northeast": "southwest", "southwest": "northeast",
       "northwest": "southeast", "southeast": "northwest"}
ORDER = ("southwest", "south", "west", "southeast", "northeast", "north", "east", "northwest")

def step(line, timeout=24, pause=1.2):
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
    c = step("kill " + who, 20, 1.4)
    if not c:
        time.sleep(2)
        c = cmd1.tail()[-1200:]
    print("KILL", flat(c)[-100:])
    if "Cannot find" in c and "You prepare" not in c and "Hp:" not in c:
        return "ok"
    if "You prepare" not in c and "You kill" not in c and "Hp:" not in c:
        print("NOENGAGE")
        return "ok"
    if "You kill" not in c:
        c = step("slash " + who + " with short sword", 18, 1.2)
        print("SLASH", flat(c)[-80:])
    if "You kill" not in c:
        c = step("bash " + who + " with mace", 18, 1.2)
        print("BASH", flat(c)[-80:])
    end = time.time() + 30
    while time.time() < end and "You kill" not in c:
        time.sleep(4)
        c = cmd1.tail()[-1000:]
    if "You kill" not in c:
        print("STILL")
        return "stop"
    got = step("get all from corpse", 14, 0.8)
    print("LOOT", flat(got)[-120:])
    step("bury corpse", 14, 0.8)
    print("KILLED", who)
    return "kill"

here = step("look", 14, 1.0)
came = None
kills = 0
for n in range(10):
    print("ROOM", n, flat(here)[-100:])
    who, lone = people(here)
    if who and lone and not any(s in who.lower() for s in SKIP):
        tid = re.sub(r"^(a|an) ", "", who.lower()).split()[-1]
        c = flat(step("consider " + tid, 14, 1.0))
        print("CON", tid, c[-80:])
        cl = c.lower()
        if any(w in cl for w in ("tougher", "stronger", "don't even")):
            print("PASS")
        elif any(w in cl for w in ("easy", "fair", "weaker", "easier")):
            result = fight(tid)
            if result == "stop":
                break
            if result == "kill":
                kills += 1
                if kills >= 2:
                    break
        else:
            print("UNSURE")
    elif who:
        print("SKIP", who)
    ex = exits_of(here)
    d = next((cand for cand in ORDER if cand in ex and cand != came), None)
    if not d:
        print("STUCK", ex)
        break
    nxt = step(d, 16, 1.0)
    if "Queued command" in nxt or any(s in nxt for s in ("What?", "Try something else", "That doesn't work")):
        print("STOP", d, flat(nxt)[-60:])
        break
    came = OPP.get(d)
    here = nxt
print("KILLS", kills)
