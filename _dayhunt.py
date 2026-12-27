import cmd1, re

SKIP = ("wizard", "troll", "priest", "watch", "shopkeep", "guard", "assassin",
        "witch", "sentry", "bacchus", "hatchett", "golem", "mercenary", "brat",
        "mother", "child", "nanna", "zombie", "warrior", "master", "dwarf")
OPP = {"north": "south", "south": "north", "east": "west", "west": "east",
       "northeast": "southwest", "southwest": "northeast",
       "northwest": "southeast", "southeast": "northwest"}
ORDER = ("southeast", "east", "south", "southwest", "northeast", "north", "west", "northwest")

def step(line, timeout=40, pause=1.5):
    return cmd1.one(line, timeout=timeout, pause=pause) or ""

def flat(c):
    return " ".join(c.split())

def exits_of(c):
    m = re.search(r"obvious exits?: ([^.]+)", flat(c), re.I)
    if not m:
        return []
    raw = m.group(1).lower().replace(" and ", ",")
    return [p.strip() for p in raw.split(",") if p.strip()]

def people(c):
    m = re.search(r"((?:A|An) [^.]{0,70}?) (is|are) standing here", flat(c))
    if not m:
        return None, False
    return m.group(1), m.group(2) == "is"

def bad_place(c):
    low = c.lower()
    return any(s in low for s in ("the shades", "mended drum", "assassins' guild",
                                  "watch house", "blood alley"))

def fight(name):
    low = name.lower()
    if any(s in low for s in SKIP):
        print("SKIP", name)
        return "ok"
    who = re.sub(r"^(a|an) ", "", low)
    c = flat(step(f"consider {who}", 22, 1.2))
    print("CON", c[-160:])
    cl = c.lower()
    if any(w in cl for w in ("stronger", "tougher", "don't even", "do not think")):
        print("PASS", who)
        return "ok"
    if not any(w in cl for w in ("easy", "fair", "weaker", "easier")):
        print("UNSURE", who)
        return "ok"
    c = step(f"kill {who}", 45, 2.0)
    for _ in range(10):
        if "You kill" in c or "Cannot find any living" in c:
            break
        hm = re.search(r"Hp: (\d+)", c)
        if hm and int(hm.group(1)) < 400:
            print("HURT", who)
            return "stop"
        c = step(f"slash {who} with short sword", 45, 1.8)
    if "You kill" not in c and "Cannot find any living" not in c:
        print("STILL", who)
        return "stop"
    got = step("get all from corpse", 22, 1.1)
    for item in re.findall(r"You get (.+?) from", got):
        step("put " + item + " in backpack", 18, 1.0)
    step("bury corpse", 20, 1.0)
    print("KILLED", who)
    return "kill"

here = step("look", 22, 1.2)
came = None
kills = 0
for n in range(18):
    print("ROOM", n, flat(here)[-220:])
    if bad_place(here):
        print("LEAVE BAD")
        break
    low = here.lower()
    if "it's dark" in low or "it is dark" in low:
        print("DARK")
    else:
        who, lone = people(here)
        if who and lone:
            result = fight(who)
            if result == "stop":
                break
            if result == "kill":
                kills += 1
                if kills >= 6:
                    print("ENOUGH", kills)
                    break
        elif who:
            print("GROUP", who)
    ex = exits_of(here)
    d = None
    for cand in ORDER:
        if cand in ex and cand != came:
            d = cand
            break
    if not d:
        print("STUCK", ex)
        break
    nxt = step(d, 22, 1.3)
    if "What?" in nxt or "Try something else" in nxt:
        print("FAIL", d)
        break
    came = OPP.get(d)
    here = nxt
print("KILLS", kills)
print("DONE")
