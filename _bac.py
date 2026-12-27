import cmd1

def step(line, timeout=40):
    c = cmd1.one(line, timeout=timeout, pause=1.8) or ""
    print("---", line)
    print(c[-700:])
    return c

step("commands")
