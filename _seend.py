import cmd1

def show(tag, chunk):
    flat = " ".join(chunk.split())
    print(tag, flat[-280:])

for n in range(6):
    chunk = cmd1.one("southeast", 25, 1.4)
    show("MOVE", chunk)
    if "what?" in chunk.lower() or "doesn't work" in chunk.lower():
        print("STOP")
        break
    look = cmd1.one("look", 20, 1.0)
    show("LOOK", look)
    if "shop" in look.lower() or "store" in look.lower() or "counter" in look.lower():
        print("FOUND")
        break
