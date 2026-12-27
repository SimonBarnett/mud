import cmd1

def flat(chunk):
    return " ".join(chunk.split())

def recover(name, limit):
    n = 0
    for _ in range(limit):
        got = flat(cmd1.one(f"get {name}", 22, 1.2)).lower()
        print("GET", name, got[-120:])
        if "you get" not in got:
            break
        put = flat(cmd1.one(f"put {name} in backpack", 22, 1.1))
        print("PUT", put[-100:])
        n += 1
    print("KEPT", n, name)

recover("slip of paper", 12)
recover("creator collector card", 14)
print("---PACK---")
print(flat(cmd1.one("look in backpack", 22, 1.2))[-600:])
