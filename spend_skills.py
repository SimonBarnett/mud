import cmd1

order = [
    "fighting.defence.parrying",
    "fighting.special",
    "fighting.special.tactics",
    "adventuring.health",
]
for skill in order:
    for _ in range(40):
        chunk = cmd1.one("advance " + skill, 25, 1.5)
        low = chunk.lower()
        if "you advance" in low:
            hits = [x for x in chunk.splitlines() if "advance your skill" in x]
            print(hits[-1] if hits else "advanced " + skill)
            continue
        print("STOP", skill)
        print(chunk[-400:])
        break
