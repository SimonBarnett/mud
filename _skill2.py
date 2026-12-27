import cmd1, re

def step(line, timeout=45):
    c = cmd1.one(line, timeout=timeout, pause=1.6) or ""
    body = re.sub(r">>.*", "", c.split("obvious exits", 1)[0])
    print("AT", " ".join(body.split())[:200])
    m = re.search(r"obvious exits?: ([^.]+)", c, re.I)
    ex = [p.strip() for p in m.group(1).lower().replace(" and ", ",").replace("\n", " ").split(",")] if m else []
    print("EX", ex)
    return c, ex

here, ex = step("look")
# move to the corner that has southeast onto Widdershins
for _ in range(6):
    if "southeast" in ex and re.search(r"Widdershins|southwest corner", here, re.I):
        break
    if "southwest" in ex:
        here, ex = step("southwest")
        continue
    if "south" in ex and "southeast" not in ex:
        here, ex = step("south")
        continue
    break

for _ in range(16):
    if re.search(r"Hatchett", here):
        print("HATCHETT")
        break
    if re.search(r"southeast and southwest", here) and re.search(r"palace|Headquarters|gate", here, re.I) and "southwest" in ex:
        # palace gate
        if re.search(r"exits: southeast and southwest", here, re.I) or ex == ["southeast", "southwest"] or set(ex) <= {"southeast", "southwest"}:
            here, ex = step("southwest")
            continue
    if re.search(r"Upper Broadway", here) and "northwest" in ex and not re.search(r"Widdershins", here):
        here, ex = step("northwest")
        continue
    if "southeast" in ex and re.search(r"Widdershins|Broadway", here):
        d = "southeast"
    elif re.search(r"Widdershins", here):
        d = "east" if "east" in ex else ("south" if "south" in ex else ("southeast" if "southeast" in ex else None))
        if d == "southwest":
            d = None
    elif "southeast" in ex:
        d = "southeast"
    elif "east" in ex:
        d = "east"
    else:
        d = None
    if d not in ex:
        print("STUCK", ex)
        break
    # never west into fools, never southwest into the post office if the room says post office to the southwest
    if d == "southwest" and re.search(r"post office", here, re.I):
        print("SKIP PO")
        break
    here, ex = step(d)
else:
    print("DONE LOOP")
