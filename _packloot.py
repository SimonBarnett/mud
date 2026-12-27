import cmd1

items = [
    "scuffed leather shoes",
    "bronze ring",
    "scarlet linen gown",
    "small knife",
    "silver rings",
    "black leather shoes",
    "grey worsted skirt",
    "white cotton shirt",
    "white cotton tunic",
]

def flat(c):
    return " ".join((c or "").split())

for item in items:
    c = flat(cmd1.one("put " + item + " in backpack", 18, 1.0))
    print(item, "|", c[-160:])
