import cmd1

def flat(chunk):
    return " ".join(chunk.split())

for n in range(12):
    chunk = flat(cmd1.one("west", 22, 1.2))
    print("---", n)
    print(chunk[-480:])
    low = chunk.lower()
    if "what?" in low or "try something else" in low:
        print("STOP bad")
        break
    if "cheap street" in low and "towards cheap" not in low and "toward cheap" not in low:
        print("STOP cheap")
        break
