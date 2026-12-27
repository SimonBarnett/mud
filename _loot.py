import cmd1
for line in [
    "get dagger from corpse",
    "get torch from corpse",
    "get shoes from corpse",
    "get skirt from corpse",
    "get shirt from corpse",
    "get ring from corpse",
    "put dagger in satchel",
    "put torch in satchel",
    "put shoes in satchel",
    "put ring in satchel",
    "bury corpse",
]:
    cmd1.one(line, 20, 2.0)
