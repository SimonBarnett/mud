import cmd1, re

def step(line, timeout=35, pause=1.4):
    return cmd1.one(line, timeout=timeout, pause=pause) or ""

def flat(c):
    return " ".join((c or "").split())

who = "small brown and white dog"
seq = ["slash " + who + " with short sword",
       "bash " + who + " with mace",
       "stab " + who + " with short sword"]
c = ""
for i in range(12):
    c = step(seq[i % 3], 36, 1.5)
    print(i, flat(c)[-200:])
    if "You kill" in c or "Cannot find any living" in c:
        break
    hm = re.search(r"Hp: (\d+)", c)
    if hm and int(hm.group(1)) < 400:
        print("HURT")
        break
got = step("get all from corpse", 18, 1.0)
print("LOOT", flat(got)[-200:])
step("bury corpse", 16, 0.9)
