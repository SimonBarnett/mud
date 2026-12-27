"""Walk west along Washer Way. Do not bounce back east. Stay in fights."""
import cmd1
import _huntgp as h

OPP = {"north":"south","south":"north","east":"west","west":"east",
       "northeast":"southwest","northwest":"southeast","southeast":"northwest","southwest":"northeast"}
ORDER = ["west","southwest","northwest","south","north","southeast","northeast","east"]

last = None
kills = 0
for n in range(28):
    ch = cmd1.one("look", 16, 1.6)
    if h.fight_open(ch):
        print("OPEN")
        continue
    t = h.text()
    xs = list(__import__("re").finditer(r"Xp:\s*(\d+)", t[-12000:]))
    xv = int(xs[-1].group(1)) if xs else 0
    ppl = h.people(ch)
    ex = h.exits(ch)
    print("R", n, "XP", xv, ex, ppl)
    if xv > 50000:
        print("GOAL")
        break
    took = False
    for name in ppl:
        who = h.tid(name)
        c = cmd1.one("consider " + who, 12, 1.6)
        if not h.consider_ok(c):
            print("SKIP", who)
            continue
        print("TAKE", who)
        if h.finish(who):
            kills += 1
            loot = cmd1.one("get all from corpse", 12, 1.8)
            cmd1.one("bury corpse", 10, 1.5)
            import re
            for item in re.findall(r"(?:^|, )([a-z][^,\.\n]+)", loot):
                item = item.strip()
                if item and "cannot" not in item and "you " not in item:
                    if any(k in item for k in ("dollar","pence","coin","obol","derech")):
                        continue
                    cmd1.one("put " + item + " in backpack", 8, 1.2)
        took = True
        break
    if took or h.fight_open(h.text()):
        continue
    choices = [d for d in ORDER if d in ex and d != OPP.get(last)]
    if not choices:
        choices = [d for d in ORDER if d in ex]
    if not choices:
        print("STUCK")
        break
    step = choices[0]
    # ferry room: west and south only. Always west, never linger.
    if "turnstile" in ch and "west" in ex:
        step = "west"
    print("GO", step)
    cmd1.one(step, 16, 1.8)
    last = step
print("DONEKILLS", kills)
