import time, cmd1

specs = [
    "kill man",
    "bash man with mace",
    "smash man with mace",
    "beat man with mace",
    "shove man",
    "trip man",
    "feint man",
    "bash man with mace",
    "smash man with mace",
]

def dead(text):
    return "You kill" in text or "Cannot find any living" in text

for line in specs:
    recent = cmd1.tail()[-1800:]
    if dead(recent) and line != "kill man":
        print("STOP", line)
        break
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    deadline = time.time() + 18
    chunk = ""
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(3.2)
            t = cmd1.tail()
            i = t.rfind(">> '" + line + "'")
            chunk = t[i:] if i >= 0 else t[-1600:]
            break
        time.sleep(0.15)
    print("---", line)
    print(chunk[-700:])
    if dead(chunk):
        break
