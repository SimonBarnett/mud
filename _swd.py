import cmd1

for n in range(15):
    chunk = " ".join(cmd1.one("advance fighting.melee.sword", 22, 1.3).split())
    low = chunk.lower()
    if "you advance" in low:
        i = low.rfind("you advance")
        print(chunk[i:i+160])
        continue
    print("STOP", chunk[-220:])
    break
print("DONE")
