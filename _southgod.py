import cmd1

def flat(chunk):
    return " ".join(chunk.split())

for n in range(8):
    chunk = flat(cmd1.one("south", 22, 1.2))
    print("---", n, chunk[-500:])
    low = chunk.lower()
    if "god street" in low and "small gods" not in low:
        print("STOP god")
        break
    if "what?" in low or "try something else" in low:
        print("STOP bad")
        break
