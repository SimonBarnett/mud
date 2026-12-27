import cmd1

def flat(chunk):
    return " ".join(chunk.split())

bought = 0
for n in range(10):
    chunk = flat(cmd1.one("buy lightable torch", 25, 1.3))
    print(n, chunk[-180:])
    low = chunk.lower()
    if "you buy" not in low:
        print("STOP")
        break
    bought += 1
    put = flat(cmd1.one("put lightable torch in backpack", 22, 1.1))
    print("PUT", put[-120:])
print("BOUGHT", bought)
