import hunt_loop as h


def say(cmd: str, timeout: float = 25) -> str:
    text = h.plain(h.send(cmd, timeout=timeout))
    print(text)
    return text


look = say("look")
if "banks everywhere" not in look.lower() and "uncomfortable couches" not in look.lower():
    if "northeast" not in h.exits_of(look):
        print("FAULT bank exit missing")
        raise SystemExit(2)
    say("northeast")
    look = say("look")
if "banks everywhere" not in look.lower() and "uncomfortable couches" not in look.lower():
    print("FAULT not in bank")
    raise SystemExit(2)

for _ in range(80):
    got = say("get 100 pence from bp")
    low = got.lower()
    if "not enough" in low or "cannot find" in low or "can't find" in low:
        break
    if "you get" not in low:
        print("FAULT get 100 pence")
        raise SystemExit(2)
    dep = say("deposit 100 pence")
    if "you give the teller" not in dep.lower():
        print("FAULT deposit 100 pence")
        raise SystemExit(2)
else:
    print("FAULT pence loop cap")
    raise SystemExit(2)

got = say("get shrapnel from bp")
print("SHRAPNEL", " ".join(got.split())[-200:])
dep = say("deposit shrapnel")
print("DEPOSIT", " ".join(dep.split())[-200:])
print("DONE")
