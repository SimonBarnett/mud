import cmd1

def flat(chunk):
    return " ".join(chunk.split())

for n in range(8):
    chunk = flat(cmd1.one("west", 22, 1.2))
    print("---", n)
    print(chunk[-520:])
    low = chunk.lower()
    if "what?" in low or "try something else" in low:
        print("STOP bad")
        break
    if "this is cheap street" in low or "you are on cheap" in low or "junction of cheap" in low or "cheap street and" in low:
        print("STOP here")
        break
