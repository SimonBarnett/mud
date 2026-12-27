import cmd1, re

def step(line):
    c = cmd1.one(line, timeout=45, pause=1.6) or ""
    body = re.sub(r">>.*", "", c.split("obvious exits", 1)[0])
    print("AT", " ".join(body.split())[:170])
    return c

step("southwest")
step("southwest")
c = step("northwest")
if "southwest" in c.lower() and re.search(r"gate", c, re.I):
    c = step("southwest")
print("HERE", "Hatchett" in c)
