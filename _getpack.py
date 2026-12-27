import cmd1

items = [
    "plain leather boots",
    "short undyed trousers",
    "plain black dress",
    "hole-ridden leather shoes",
    "brass ring",
    "dagger",
]

def flat(c):
    return " ".join((c or "").split())

for item in items:
    g = flat(cmd1.one("get " + item, 16, 0.9))
    print("GET", item, g[-100:])
    if "You get" not in g and "You pick" not in g:
        continue
    p = flat(cmd1.one("put " + item + " in backpack", 16, 0.9))
    print("PUT", p[-100:])
