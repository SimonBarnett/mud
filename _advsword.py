import cmd1

def flat(c):
    return " ".join((c or "").split())

for n in range(12):
    chunk = flat(cmd1.one("advance fighting.melee.sword", 25, 1.4))
    print(n, chunk[-360:])
    low = chunk.lower()
    if "lack of experience" in low or "cannot advance" in low or "not enough" in low:
        print("STOP")
        break
    if "you advance" not in low and "advanced" not in low:
        print("STOP unknown")
        break
print("DONE")
