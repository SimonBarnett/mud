import cmd1, re

def step(d):
    c = cmd1.one(d, timeout=45, pause=1.6) or ""
    if "Try something else" in c:
        print("FAIL", d)
        return None
    body = re.sub(r">>.*", "", c.split("obvious exits", 1)[0])
    one = " ".join(body.split())
    print("AT", one[:210])
    low = c.lower()
    if "mime" in low or "sacharissa" in low or "laces" in low:
        print("QUEST")
    return c

for _ in range(16):
    c = step("southeast")
    if not c:
        break
    if re.search(r"This is the (Plaza|Street of Small Gods)|you are on the Plaza|Broken Moons", c, re.I):
        if not re.search(r"toward its junction", c, re.I):
            print("THERE")
            break
    if "Upper Broadway" not in c and "Broadway" not in c:
        print("LEFT BROADWAY")
        break
