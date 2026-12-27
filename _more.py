import cmd1, re, time
SKIP = ("wizard", "troll", "priest", "watch", "guard", "mercenary", "master", "warrior", "child")

def step(line, timeout=20, pause=1.2):
    return cmd1.one(line, timeout=timeout, pause=pause) or ""

def flat(c):
    return " ".join((c or "").split())

def people(c):
    m = re.search(r"((?:A|An) [^.]{0,60}?) (is|are) standing here", flat(c))
    if not m:
        return None, False
    return m.group(1), m.group(2) == "is"

def fight(tid):
    c = step("kill " + tid, 18, 1.3)
    print("KILL", flat(c)[-80:])
    if "You prepare" not in c and "You kill" not in c:
        return
    if "You kill" not in c:
        c = step("slash " + tid + " with short sword", 16, 1.1)
    if "You kill" not in c:
        c = step("bash " + tid + " with mace", 16, 1.1)
    end = time.time() + 28
    while time.time() < end and "You kill" not in c:
        time.sleep(4)
        c = cmd1.tail()[-900:]
    print("DEAD" if "You kill" in c else "STILL")
    if "You kill" in c:
        print(flat(step("get all from corpse", 14, 0.8))[-100:])
        step("bury corpse", 14, 0.8)

here = step("look", 14, 1.0)
for n in range(6):
    print("R", flat(here)[-90:])
    who, lone = people(here)
    if who and lone and not any(s in who.lower() for s in SKIP):
        tid = who.lower().split()[-1]
        c = flat(step("consider " + tid, 14, 1.0))
        print("CON", c[-70:])
        if any(w in c.lower() for w in ("easy", "weaker", "easier", "fair")) and "tougher" not in c.lower():
            fight(tid)
            break
    low = flat(here).lower()
    d = "south" if "south" in low.split("obvious exits")[-1] else ("southwest" if "southwest" in low.split("obvious exits")[-1] else None)
    if not d:
        print("STUCK")
        break
    here = step(d, 16, 1.0)
    if "What?" in here or "Try something else" in here:
        print("FAIL")
        break
