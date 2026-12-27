import cmd1

def flat(chunk):
    return " ".join(chunk.split())

for n in range(10):
    chunk = flat(cmd1.one("northwest", 22, 1.2))
    print("---", n)
    print(chunk[-500:])
    low = chunk.lower()
    if "what?" in low or "try something else" in low:
        print("STOP bad")
        break
    if "hartley" in low or "j. r." in low or "j.r." in low:
        print("STOP shop")
        break
    # on Cheap when the room says this is Cheap, not "towards Cheap"
    if "this is cheap" in low or "cheap street." in low or "on cheap street" in low:
        print("STOP on cheap")
        break
