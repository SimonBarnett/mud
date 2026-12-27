import time
import cmd1

items = [
    "cotton shirt",
    "cotton shirt",
    "cotton shirt",
    "cotton shirt",
    "cotton shirt",
    "cotton shirt",
    "worsted skirt",
    "worsted skirt",
    "worsted skirt",
    "worsted trousers",
    "worsted trousers",
    "worsted trousers",
    "worsted trousers",
    "flannel shirt",
    "brass necklace",
    "cotton skirt",
    "large leather boots",
    "large leather boots",
    "purple-black trousers",
    "purple-black trousers",
    "grey tunic",
    "silver ring",
    "t-shirt",
    "wool skirt",
    "silver necklace",
    "gold ring",
    "gold ring",
    "white dress",
    "white dress",
    "baggy trousers",
    "chisel",
    "raincoat",
    "apron",
    "copper medallion",
    "sandals",
    "leather cap",
    "breeches",
    "hard leather boots",
    "plain leather boots",
    "copper necklace",
    "copper necklace",
    "copper ring",
    "copper ring",
    "copper ring",
]

def send(line, timeout=22):
    b = cmd1.log.stat().st_size
    cmd1.cmds.open("a", encoding="utf-8", newline="\n").write(line + "\n")
    pat = ">> '" + line + "'"
    deadline = time.time() + timeout
    while time.time() < deadline:
        if cmd1.log.stat().st_size > b + 2:
            time.sleep(1.5)
            t = cmd1.tail()
            i = t.rfind(pat)
            chunk = t[i:] if i >= 0 else t[-1600:]
            print(chunk[-500:])
            return chunk
        time.sleep(0.2)
    print("TIMEOUT", line)
    return "TIMEOUT"

for name in items:
    chunk = send("get " + name + " from backpack")
    low = chunk.lower()
    if "timeout" in low or "cannot find" in low or "don't have" in low:
        print("SKIP", name)
        continue
    chunk = send("sell " + name)
    low = chunk.lower()
    if "you sell" in low:
        continue
    send("put " + name + " in backpack")
print("DONE")
