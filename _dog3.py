import cmd1, re

def step(line, timeout=35, pause=1.4):
    return cmd1.one(line, timeout=timeout, pause=pause) or ""

def flat(c):
    return " ".join((c or "").split())

c = step("kill dog", 30, 1.6)
print("ENGAGE", flat(c)[-180:])
seq = ["slash dog with short sword", "bash dog with mace", "stab dog with short sword"]
for i in range(10):
    if "You kill" in c or "Cannot find any living" in c:
        break
    c = step(seq[i % 3], 36, 1.5)
    print(i, flat(c)[-200:])
    hm = re.search(r"Hp: (\d+)", c)
    if hm and int(hm.group(1)) < 400:
        print("HURT")
        break
print("LOOT", flat(step("get all from corpse", 18, 1.0))[-180:])
step("bury corpse", 16, 0.9)
