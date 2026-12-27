import cmd1, re, time

SKIP = ("wizard", "troll", "priest", "watch", "guard", "mercenary", "master", "warrior", "child", "brat")

def step(line, timeout=22, pause=1.2):
    return cmd1.one(line, timeout=timeout, pause=pause) or ""

def flat(c):
    return " ".join((c or "").split())

def people(c):
    m = re.search(r"((?:A|An) [^.]{0,60}?) (is|are) standing here", flat(c))
    if not m:
        return None, False
    return m.group(1), m.group(2) == "is"

here = step("look", 14, 1.0)
for n in range(5):
    print("ROOM", flat(here)[-100:])
    who, lone = people(here)
    if who and lone and not any(s in who.lower() for s in SKIP):
        tid = who.lower().split()[-1]
        c = flat(step("consider " + tid, 14, 1.0))
        print("CON", c[-90:])
        if any(w in c.lower() for w in ("easy", "fair", "weaker", "easier")) and "tougher" not in c.lower() and "stronger" not in c.lower():
            c = step("kill " + tid, 18, 1.4)
            print("KILL", flat(c)[-80:])
            if "You kill" not in c:
                c = step("slash " + tid + " with short sword", 18, 1.2)
            if "You kill" not in c:
                c = step("bash " + tid + " with mace", 18, 1.2)
            end = time.time() + 24
            while time.time() < end and "You kill" not in c:
                time.sleep(4)
                c = cmd1.tail()[-1000:]
            print("END", "KILL" if "You kill" in c else "STILL")
            if "You kill" in c:
                print(flat(step("get all from corpse", 14, 0.8))[-120:])
                step("bury corpse", 14, 0.8)
            break
    if "south" not in flat(here).lower().split("obvious exits")[-1]:
        # still try south if listed
        pass
    nxt = step("south", 16, 1.0)
    if any(s in nxt for s in ("What?", "Try something else", "That doesn't work")):
        print("NO SOUTH")
        break
    here = nxt
