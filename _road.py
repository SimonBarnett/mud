import cmd1, re

SKIP = ("wizard", "troll", "priest", "watch", "shopkeep", "guard", "assassin",
        "witch", "sentry", "bacchus", "hatchett", "golem")

def step(line, timeout=50):
    return cmd1.one(line, timeout=timeout, pause=2.0) or ""

def exits_of(c):
    m = re.search(r"obvious exits?: ([^.]+)", c, re.I)
    if not m:
        return []
    return [p.strip() for p in m.group(1).lower().replace(" and ", ",").replace("\n", " ").split(",")]

def people(c):
    m = re.search(r"\n\s+((?:A|An) .+?) (is|are) standing here", c)
    if not m:
        return None, False
    return m.group(1), m.group(2) == "is"

def ground_bits(c):
    m = re.search(r"lamp[^.]{0,80}?and (.+?) (?:is|are) on the (?:ground|floor)", c, re.I)
    if not m:
        m = re.search(r"((?:A|An|\d).+?) (?:is|are) on the (?:ground|floor)", c)
    if not m:
        return []
    raw = m.group(1)
    raw = re.sub(r"^and ", "", raw)
    parts = re.split(r", and |, | and ", raw)
    out = []
    for p in parts:
        p = p.strip()
        if not p or "lamp" in p.lower() or "burnt torch" in p.lower():
            continue
        out.append(p)
    return out

def stash(name):
    if re.search(r"pence|dollar|coin", name, re.I):
        return
    # short token
    token = name
    token = re.sub(r"^(a|an|the|pair of|some) ", "", token, flags=re.I)
    step(f"put {token} in backpack")

def fight(name):
    low = name.lower()
    if any(s in low for s in SKIP):
        print("SKIP", name)
        return
    c = step(f"consider {low.removeprefix('a ').removeprefix('an ')}")
    if any(w in c.lower() for w in ("stronger", "don't even", "do not", "much tougher", "too ")):
        print("PASS", name)
        return
    if not any(w in c.lower() for w in ("easy", "fair", "weaker")):
        print("UNSURE", name)
        return
    who = re.sub(r"^(a|an) ", "", low)
    c = step(f"kill {who}", timeout=70)
    for _ in range(6):
        if "You kill" in c:
            break
        c = step(f"smash {who} with mace", timeout=70)
    if "You kill" not in c:
        print("STILL FIGHTING")
        raise SystemExit(2)
    c = step("look at corpse")
    for item in ground_bits(c.replace("corpse", "ground")):
        step("get " + re.sub(r"^(a|an|the) ", "", item, flags=re.I) + " from corpse")
        stash(item)
    # also explicit gets from the corpse sentence
    m = re.search(r"The corpse (?:has|contains) (.+?)\.", c)
    if not m:
        m = re.search(r"On the corpse (?:is|are) (.+?)\.", c)
    step("bury corpse")

# start from the current room text by looking
here = step("look")
mode = "east"
for _ in range(40):
    for item in ground_bits(here):
        nm = re.sub(r"^(a|an|the) ", "", item, flags=re.I)
        step("get " + nm)
        stash(item)
    who, lone = people(here)
    if who and lone:
        fight(who)
    elif who:
        print("GROUP", who)
    if re.search(r"Queen Shelox|larger one", here, re.I) and mode == "shop":
        break
    if re.search(r"outside the infamous Mended Drum|sturdy door", here, re.I):
        mode = "shop"
    if mode == "east" and re.search(r"Ettercap", here) and re.search(r"Merchants", here) and re.search(r"Short Street", here):
        mode = "north"
    ex = exits_of(here)
    if mode == "east":
        d = "east" if "east" in ex else ("southeast" if "southeast" in ex else None)
    elif mode == "north":
        d = "north" if "north" in ex else None
    else:
        d = "east" if "east" in ex else None
    if not d:
        print("STUCK", mode, ex)
        break
    here = step(d)
    if "Try something else" in here:
        print("FAIL", d)
        break
else:
    print("LOOP END")

print("MODE", mode)
