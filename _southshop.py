import cmd1

for n in range(8):
    chunk = cmd1.one("look", 25, 1.2)
    flat = " ".join(chunk.split())
    print("LOOK", flat[-350:])
    low = flat.lower()
    if "general" in low or "shop" in low:
        print("FOUND")
        break
    cmd1.one("south", 25, 1.4)
    print("SOUTH")
