import cmd1

for line in ("skills", "inv", "look in backpack", "score"):
    chunk = cmd1.one(line, 25, 2.0)
    print("====", line)
    print(chunk[-2200:])
    if "return to continue" in chunk.lower() or chunk.rstrip().endswith("Choice:"):
        more = cmd1.one("", 15, 1.5)
        print(more[-800:])
q = cmd1.one("quit", 20, 2.0)
print("==== quit")
print(q[-500:])
