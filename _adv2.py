import cmd1

def step(line):
    c = cmd1.one(line, timeout=40, pause=1.5) or ""
    print("---", line)
    print(c[-400:])
    return c

for skill in (
    "fighting.defence.parrying",
    "fighting.special",
    "fighting.special.tactics",
    "adventuring.health",
):
    for _ in range(15):
        c = step(f"advance {skill}")
        if "you advance" not in c.lower():
            break
