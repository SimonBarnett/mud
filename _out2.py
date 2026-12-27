import cmd1, re

plan = ["west", "west", "west", "west", "west", "west", "north", "north", "north"]

def flat(t):
    return re.sub(r"\s+", " ", t)

for step in plan:
    chunk = cmd1.one(step, 25, 2.5)
    f = flat(chunk)
    print("STEP", step)
    if "Street of Small Gods" in f and "obvious exits" in f and "entrance hall" not in f:
        print("STREET")
        print(f[-500:])
        break
    if "What?" in chunk or "doesn't work" in chunk or "Try something" in chunk:
        print("FAIL")
        print(f[-400:])
        break
