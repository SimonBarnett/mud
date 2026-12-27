import cmd1, re

SKIP = ("wizard", "troll", "priest", "watch", "shopkeep", "guard", "assassin",
        "witch", "sentry", "bacchus", "hatchett", "golem", "mercenary", "brat",
        "mother", "child", "nanna", "zombie", "warrior", "master", "dwarf")

def step(line, timeout=35, pause=1.3):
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
    seq = ["slash " + who + " with short sword", "bash " + who + " with mace",
           "stab " + who + " with short sword"]
    c = ""
    for i in range(12):
        c = step(seq[i % 3], 35, 1.5)
        low = c.lower()
        if "cannot be used" in low or "too unwieldy" in low or "see syntax" in low:
            print("NO", seq[i % 3])
            continue
        if "You kill" in c or "Cannot find any living" in c:
            break
        hm = re.search(r"Hp: (\d+)", c)
        if hm and int(hm.group(1)) < 400:
            print("HURT")
            return False
    print(flat(c)[-240:])
    if "You kill" not in c and "Cannot find any living" not in c:
        print("STILL")
        return False
    got = step("get all from corpse", 18, 1.0)
    print("LOOT", flat(got)[-200:])
    for item in re.findall(r"You get (.+?) from", got):
        step("put " + item + " in backpack", 16, 0.8)
    step("bury corpse", 16, 0.9)
    return True

here = step("look", 18, 1.0)
for n in range(12):
    print("ROOM", n, flat(here)[-150:])
    who, lone = people(here)
    if who and lone and not any(s in who.lower() for s in SKIP):
        who2 = re.sub(r"^(a|an) ", "", who.lower())
        c = flat(step("consider " + who2, 18, 1.0))
        print("CON", c[-120:])
        if any(w in c.lower() for w in ("easy", "fair", "weaker", "easier")) and not any(w in c.lower() for w in ("stronger", "tougher")):
            ok = fight(who2)
            print("FOUGHT", who2, ok)
            break
        print("PASS")
    elif who:
        print("SKIPORGROUP", who)
    ex = exits_of(here)
    d = "northwest" if "northwest" in ex else ("west" if "west" in ex else ("north" if "north" in ex else None))
    if not d:
        print("STUCK", ex)
        break
    here = step(d, 18, 1.1)
    if "What?" in here:
        print("FAIL")
        break
