import cmd1
for n in range(8):
    chunk = cmd1.one("gather carrot", 20, 2.0)
    low = chunk.lower()
    if "you gather" in low or "you pick" in low or "carrot" in low and "unable" not in low and "cannot" not in low and "fail" not in low:
        if "you " in low and "carrot" in low:
            print("GOT", n)
            break
    if n == 7:
        print("NO CARROT")
