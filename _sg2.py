import cmd1

def flat(chunk):
    return " ".join(chunk.split())

for n in range(6):
    chunk = flat(cmd1.one("south", 22, 1.2))
    print("---", n)
    print(chunk[-650:])
    low = chunk.lower()
    if "heroes street" in low and "obvious exit" in low:
        # stop when the room itself is the junction (exits mention more than n/s)
        if "east" in low or "west" in low:
            if "towards a junction" not in low and "little way south" not in low:
                print("STOP junction")
                break
    if "what?" in low:
        print("STOP bad")
        break
