import cmd1

def step(line):
    return cmd1.one(line, timeout=40, pause=2.0)

c = step("sell medium satchel")
print("RESULT", (c or "")[-400:])
