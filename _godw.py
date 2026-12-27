import cmd1

def flat(chunk):
    return " ".join(chunk.split())

for n in range(14):
    chunk = flat(cmd1.one("west", 22, 1.2))
    print("---", n)
    print(chunk[-550:])
    low = chunk.lower()
    if "what?" in low or "try something else" in low:
        print("STOP bad")
        break
    if "cheap street" in low and "obvious exit" in low:
        print("STOP cheap")
        break
    if "hartley" in low:
        print("STOP hartley")
        break
