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

for step in ("east", "northwest", "southwest"):
    ch = cmd1.one(step, 14, 1.4)
    f = flat(ch)
    print("STEP", step, exits(ch), "HATCHETT" if "hatchett" in f.lower() else f[f.lower().find("this"):f.lower().find("this")+80])
    if "one obvious exit" in f.lower():
        print("INSIDE")
        break
    if "hatchett" in f.lower():
        break
