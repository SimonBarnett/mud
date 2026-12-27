import cmd1, re

SKIP = ("wizard", "troll", "priest", "watch", "shopkeep", "guard", "assassin",
        "witch", "sentry", "bacchus", "hatchett", "golem", "mercenary", "brat",
        "mother", "child", "nanna", "zombie", "warrior", "master", "dwarf")
BAD = ("the shades", "mended drum", "blood alley", "watch house", "journey east")
OPP = {"north": "south", "south": "north", "east": "west", "west": "east",
       "northeast": "southwest", "southwest": "northeast",
       "northwest": "southeast", "southeast": "northwest"}
ORDER = ("east", "northeast", "north", "southeast", "south", "northwest", "west", "southwest")

def step(line, timeout=35, pause=1.3):
    return cmd1.one(line, timeout=timeout, pause=pause) or ""

def flat(c):
    return " ".join(c.split())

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
    seq = ["slash " + who + " with short sword",
           "bash " + who + " with mace",
           "stab " + who + " with short sword"]
    c = ""
    for i in range(12):
        cmd = seq[i % 3]
        c = step(cmd, 36, 1.5)
        bit = flat(c)[-160:]
        print("DO", cmd)
        print(bit)
        low = c.lower()
        if "cannot be used" in low or "too unwieldy" in low:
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
    got = step("get all from corpse", 18, 1.0)
    print("LOOT", flat(got)[-220:])
    step("bury corpse", 16, 0.9)
    print("KILLED", who)
    return "kill"

here = step("look", 18, 1.0)
came = None
kills = 0
seen = []
for n in range(16):
    sig = flat(here)[:140]
    print("ROOM", n, flat(here)[-170:])
    low = here.lower()
    if any(b in low for b in BAD):
        print("BAD")
        break
    if sig in seen:
        print("LOOP")
        break
    seen.append(sig)
    who, lone = people(here)
    if who and lone and not any(s in who.lower() for s in SKIP):
        who2 = re.sub(r"^(a|an) ", "", who.lower())
        c = flat(step("consider " + who2, 18, 1.0))
        print("CON", c[-130:])
        cl = c.lower()
        if any(w in cl for w in ("tougher", "stronger", "don't even")):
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
    nxt = step(d, 20, 1.2)
    if "What?" in nxt or "Try something else" in nxt or "That doesn't work" in nxt:
        print("FAIL", d)
        break
    came = OPP.get(d)
    here = nxt
print("KILLS", kills)
