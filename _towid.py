import cmd1, re

SKIP = ("wizard", "troll", "priest", "watch", "shopkeep", "guard", "assassin",
        "witch", "sentry", "bacchus", "hatchett", "golem", "mercenary", "brat",
        "mother", "child", "nanna", "zombie", "warrior", "master")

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

def lit(c):
    low = c.lower()
    return "it's dark" not in low and "it is dark" not in low

def people(c):
    m = re.search(r"((?:A|An) [^.]{0,80}?) (is|are) standing here", flat(c))
    if not m:
        return None, False
    return m.group(1), m.group(2) == "is"

def fight(name):
    low = name.lower()
    if any(s in low for s in SKIP):
        print("SKIP", name)
        return True
    who = re.sub(r"^(a|an) ", "", low)
    c = flat(step(f"consider {who}"))
    print("CON", c[-180:])
    cl = c.lower()
    if any(w in cl for w in ("stronger", "tougher", "don't even", "do not think")):
        print("PASS", who)
        return True
    if not any(w in cl for w in ("easy", "fair", "weaker", "easier")):
        print("UNSURE", who)
        return True
    c = step(f"kill {who}", timeout=50, pause=2.0)
    for n in range(8):
        if "You kill" in c or "Cannot find any living" in c:
            break
        cmd = f"bash {who} with mace" if n % 2 == 0 else f"slash {who} with short sword"
        c = step(cmd, timeout=50, pause=1.8)
    if "You kill" not in c and "Cannot find any living" not in c:
        print("STILL", who)
        return False
    step("get all from corpse", timeout=20, pause=1.1)
    step("bury corpse", timeout=20, pause=1.1)
    print("KILLED", who)
    return True

here = step("look", timeout=22, pause=1.2)
for n in range(16):
    print("ROOM", n, flat(here)[-280:])
    if re.search(r"Robert Hatchett", here, re.I):
        print("AT GUILD")
        break
    low = flat(here).lower()
    if "upper broadway" in low and "fork" in low or "palace gate" in low or "patrician's palace" in low and "gate" in low:
        print("AT FORK")
        break
    if lit(here):
        who, lone = people(here)
        if who and lone:
            if not fight(who):
                break
        elif who:
            print("GROUP", who)
    else:
        print("DARK")
    ex = exits_of(here)
    d = None
    if "upper broadway" in low:
        d = "northwest" if "northwest" in ex else None
        print("FORK EX", ex)
        break
    for cand in ("southeast", "east", "south"):
        if cand in ex:
            d = cand
            break
    if not d:
        print("STUCK", ex)
        break
    here = step(d, timeout=22, pause=1.3)
    if "What?" in here or "Try something else" in here:
        print("FAIL", d)
        break
print("DONE")
