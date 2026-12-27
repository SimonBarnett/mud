import cmd1

def step(line):
    c = cmd1.one(line, timeout=40, pause=1.5) or ""
    print("---", line)
    print(c[-300:])
    return c

step("put boots in backpack")
