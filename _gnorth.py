import cmd1, re

SKIP = ("wizard", "troll", "priest", "watch", "shopkeep", "guard", "assassin",
        "witch", "sentry", "mercenary", "brat", "mother", "child", "zombie",
        "warrior", "master", "dwarf", "hatchett")

def step(line, timeout=35, pause=1.3):
    return cmd1.one(line, timeout=timeout, pause=pause) or ""

def flat(c):
    return " ".join(c.split())

def people(c):
    m = re.search(r"((?:A|An) [^.]{0,70}?) (is|are) standing here", flat(c))
    if not m:
        return None, False
    return m.group(1), m.group(2) == "is"

def fight(who):
    seq = ["slash " + who + " with short sword", "bash " + who + " with mace",
           "stab " + who + " with short sword"]
    c = ""
    for i in range(12):
        cmd = seq[i % 3]
        c = step(cmd, 35, 1.5)
        print("DO", cmd, flat(c)[-180:])
        if "You kill" in c or "Cannot find any living" in c:
            break
    got = step("get all from corpse", 18, 1.0)
    print("LOOT", flat(got)[-180:])
    step("bury corpse", 16, 0.9)
    return "You kill" in c

here = step("look", 18, 1.0)
for n in range(8):
    print("ROOM", flat(here)[-140:])
    who, lone = people(here)
    if who and lone and not any(s in who.lower() for s in SKIP):
        who2 = re.sub(r"^(a|an) ", "", who.lower())
        c = flat(step("consider " + who2, 18, 1.0))
        print("CON", c[-100:])
        if any(w in c.lower() for w in ("easy", "fair", "weaker", "easier")) and "tougher" not in c.lower() and "stronger" not in c.lower():
            print("RESULT", fight(who2))
            break
    else:
        print("NO", who)
    if "north" not in flat(here).lower():
        print("NO NORTH")
        break
    here = step("north", 18, 1.1)
