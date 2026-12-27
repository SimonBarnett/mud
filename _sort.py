import time
import cmd1

cmds = [
    "slash pallid brat with short sword",
    "stab pallid brat with short sword",
    "slice pallid brat with short sword",
    "slash pallid brat with short sword",
    "stab pallid brat with short sword",
    "slice pallid brat with short sword",
]

def send(line):
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    deadline = time.time() + 16
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(2.4)
            t = cmd1.tail()
            i = t.rfind(">> '" + line + "'")
            chunk = t[i:] if i >= 0 else t[-400:]
            print(chunk[-240:])
            return chunk
        time.sleep(0.15)
    print("TIMEOUT", line)
    return ""

for line in cmds:
    if "You kill" in cmd1.tail()[-1500:]:
        print("DEAD")
        break
    time.sleep(3)
    chunk = send(line)
    if "You kill" in chunk or "You kill" in cmd1.tail()[-1200:]:
        print("DEAD")
        break
    if "cannot find" in chunk.lower() and "opportunity" not in chunk.lower():
        print("GONE")
        break
print("--- loot")
for line in (
    "look at corpse",
    "get iron mace from corpse",
    "get cutlass from corpse",
    "get torch from corpse",
    "get card from corpse",
    "get card from corpse",
):
    if "You kill" not in cmd1.tail()[-2500:] and "corpse" not in cmd1.tail()[-800:].lower():
        # still try look once
        pass
    send(line)
