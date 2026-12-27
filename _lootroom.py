import cmd1

def step(line):
    return cmd1.one(line, timeout=45, pause=2.0)

step("west")
for line in ("get 10 pence", "get silver ring", "get breeches", "get plain leather boots"):
    step(line)
for line in ("put ring in backpack", "put breeches in backpack", "put boots in backpack"):
    step(line)
