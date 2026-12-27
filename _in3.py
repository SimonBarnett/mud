import re
import cmd1
ANSI = re.compile(r"\x1b\[[0-9;]*m")

def flat(ch):
    return re.sub(r"\s+", " ", ANSI.sub("", ch))

def exits(chunk):
    ms = list(re.finditer(r"obvious exits?: ([^\.]+)", chunk, re.I|re.S))
    if not ms:
        return []
    bits = re.sub(r"\s+", " ", ms[-1].group(1)).replace(" and ", ", ")
    want = ("north","south","east","west","northeast","northwest","southeast","southwest")
    return [p.strip().lower() for p in bits.split(",") if p.strip().lower() in want]

ch = cmd1.one("northeast", 14, 1.4)
print("NE", exits(ch), "HAT" if "hatchett" in ch.lower() else "")
for i in range(6):
    ex = exits(ch)
    low = flat(ch).lower()
    if "hatchett" in low:
        print("HATCHETT")
        break
    if set(ex) == {"southeast", "southwest"}:
        step = "southwest"
    elif "northwest" in ex and "northeast" in ex and "southeast" in ex:
        step = "northwest"
    elif "northeast" in ex:
        step = "northeast"
    elif "northwest" in ex:
        step = "northwest"
    else:
        print("STUCK", ex)
        break
    ch = cmd1.one(step, 14, 1.4)
    print("STEP", step, exits(ch), "HAT" if "hatchett" in ch.lower() else "")
    if "hatchett" in ch.lower():
        print("HATCHETT")
        break
    if re.search(r"one obvious exit", ch, re.I):
        print("INSIDE")
        break
