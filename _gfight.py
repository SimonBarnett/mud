import cmd1, re

SKIP = ("wizard", "troll", "priest", "watch", "shopkeep", "guard", "assassin",
        "witch", "sentry", "bacchus", "hatchett", "golem", "mercenary", "brat",
        "mother", "child", "nanna", "zombie", "warrior", "master", "dwarf")
OPP = {"north": "south", "south": "north", "east": "west", "west": "east",
       "northeast": "southwest", "southwest": "northeast",
       "northwest": "southeast", "southeast": "northwest"}
ORDER = ("southeast", "north", "east", "south", "northeast", "southwest", "west", "northwest")

def step(line, timeout=40, pause=1.4):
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

def fight(who):
    cmds = (
        "slash " + who + " with short sword",
        "bash " + who + " with mace",
        "stab " + who + " with short sword",
    )
    c = ""
    for i in range(12):
        cmd = cmds[i % 3]
        c = step(cmd, 40, 1.6)
        if "cannot be used" in c.lower() or "too unwieldy" in c.lower():
            print("NO", cmd)
            continue
        if "You kill" in c or "Cannot find any living" in c:
            break
        hm = re.search(r"Hp: (\d+)", c)
        if hm and int(hm.group(1)) < 400:
            print("HURT")
            return "stop"
    if "You kill" not in c and "Cannot find any living" not in c:
        print("STILL", who)
        return "stop"
    got = step("get all from corpse", 20, 1.0)
    for item in re.findall(r"You get (.+?) from", got):
        step("put " + item + " in backpack", 16, 0.8)
    step("bury corpse", 18, 1.0)
    print("KILLED", who)
    return "kill"

here = step("look", 20, 1.1)
kills = 0
came = None
for n in range(14):
    print("ROOM", n, flat(here)[-180:])
    low = here.lower()
    if any(s in low for s in ("the shades", "mended drum", "blood alley")):
        print("BAD")
        break
    if "it's dark" not in low and "it is dark" not in low:
        who, lone = people(here)
        if who and lone:
            name = who.lower()
            if any(s in name for s in SKIP):
                print("SKIP", who)
            else:
                who2 = re.sub(r"^(a|an) ", "", name)
                c = flat(step("consider " + who2, 20, 1.1))
                print("CON", c[-140:])
                cl = c.lower()
                if any(w in cl for w in ("stronger", "tougher", "don't even")):
                    print("PASS")
                elif any(w in cl for w in ("easy", "fair", "weaker", "easier")):
                    result = fight(who2)
                    if result == "stop":
                        break
                    if result == "kill":
                        kills += 1
                        if kills >= 4:
                            print("ENOUGH")
                            break
                else:
                    print("UNSURE")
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
    nxt = step(d, 22, 1.2)
    if "What?" in nxt or "Try something else" in nxt:
        print("FAIL", d)
        break
    came = OPP.get(d)
    here = nxt
print("KILLS", kills)
