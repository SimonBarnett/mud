import cmd1, re

SKIP = ("wizard", "troll", "priest", "watch", "shopkeep", "guard", "assassin",
        "witch", "sentry", "golem", "horse", "hatchett", "bacchus")
ROT = ("bash {w} with mace", "smash {w} with mace", "beat {w} with mace",
       "shove {w}", "trip {w}", "feint {w}")

def step(line, timeout=50):
    c = cmd1.one(line, timeout=timeout, pause=1.6) or ""
    body = c.split("obvious exits", 1)[0]
    body = re.sub(r">>.*", "", body)
    print("AT", " ".join(body.split())[:180])
    return c

def dead(c):
    return "You kill" in c or "Cannot find any living" in c

def exits(c):
    m = re.search(r"obvious exits?: ([^.]+)", c, re.I)
    if not m:
        return []
    return [p.strip() for p in m.group(1).lower().replace(" and ", ",").replace("\n", " ").split(",") if p.strip()]

def lone(c):
    m = re.search(r"((?:A|An) .+?) (is|are) standing here", c)
    if not m or m.group(2) != "is":
        return None
    if any(s in m.group(1).lower() for s in SKIP):
        return None
    return re.sub(r"^(a|an) ", "", m.group(1).lower())

def fight(who):
    con = step(f"consider {who}")
    low = con.lower()
    if any(s in low for s in ("stronger", "tougher", "don't even", "cannot find")):
        return
    if not any(s in low for s in ("easy", "fair", "weaker")):
        return
    c = step(f"kill {who}", 70)
    i = 0
    while not dead(c) and i < 8:
        c = step(ROT[i % 6].format(w=who), 70)
        i += 1
    if "You kill" not in c and "Cannot find any living" not in c:
        raise SystemExit(2)
    c = step("look at corpse")
    blob = " ".join(re.findall(r":\s+(.+)", c))
    blob = blob.split("Its purse")[0]
    for p in re.split(r", and |, | and ", blob):
        p = re.sub(r"\(.*?\)", "", p).strip(" .")
        p = re.sub(r"^(a|an|the|pair of) ", "", p, flags=re.I)
        if p and "moth" not in p.lower():
            step(f"get {p} from corpse")
            if not re.search(r"pence|dollar", p, re.I):
                step(f"put {p} in backpack")
    step("bury corpse")

def go(d, here):
    if d not in exits(here):
        print("NO", d, exits(here))
        return None
    return step(d)

here = step("look")
if "one obvious exit: north" in here.lower() or "exit: north" in here.lower():
    here = step("north")

# east to Peasant Parade
for _ in range(8):
    if re.search(r"Peasant Parade", here) and not re.search(r"toward", here, re.I):
        break
    who = lone(here)
    if who:
        fight(who)
    d = "northeast" if "northeast" in exits(here) and "Filigree" not in here else "east"
    if d not in exits(here):
        d = "east" if "east" in exits(here) else ("northeast" if "northeast" in exits(here) else None)
    if not d:
        print("STUCK east", exits(here))
        raise SystemExit(1)
    here = step(d)
else:
    print("NO PARADE")
    raise SystemExit(1)

# southeast / east onto Widdershins, avoid west into fools and southwest into post office
for _ in range(14):
    if re.search(r"Robert Hatchett|Palace Guard headquarters", here, re.I):
        break
    if re.search(r"palace gate|Patrician's Palace", here, re.I) and "southwest" in exits(here) and re.search(r"exits: southeast and southwest|southeast and southwest", here):
        here = step("southwest")
        break
    who = lone(here)
    if who:
        fight(who)
    ex = exits(here)
    if re.search(r"Upper Broadway", here) and "northwest" in ex:
        here = step("northwest")
        continue
    if re.search(r"Widdershins", here):
        d = "east" if "east" in ex else ("southeast" if "southeast" in ex else ("south" if "south" in ex else None))
    elif "southeast" in ex:
        d = "southeast"
    elif "east" in ex:
        d = "east"
    else:
        d = None
    if not d:
        print("STUCK parade", ex)
        raise SystemExit(1)
    here = step(d)
else:
    print("NO HQ")
    raise SystemExit(1)

if not re.search(r"Hatchett", here):
    print("NOT AT HATCHETT")
    raise SystemExit(1)

for skill in (
    "fighting.defence.parrying",
    "fighting.special",
    "fighting.special.tactics",
    "adventuring.health",
):
    for _ in range(12):
        c = step(f"advance {skill}")
        if "you advance" not in c.lower():
            print("STOP", skill)
            break
