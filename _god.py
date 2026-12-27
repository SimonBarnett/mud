import hunt_loop as h

def show(cmd, timeout=25):
    text = h.plain(h.send(cmd, timeout=timeout))
    print("CMD", cmd, flush=True)
    print(text[-1800:], flush=True)
    return text.lower()

t = show("godmother")
if "syntax" in t or "godmother help" in t:
    t = show("godmother help", timeout=30)
if "yes" in t or "do you" in t or "nod" in t or "fairy" in t or "godmother" in t:
    if "nod" in t and "yes" not in t:
        t = show("nod", timeout=30)
    else:
        t = show("yes", timeout=30)
        if "nod" in t or "drum" in t or "safe" in t:
            t = show("nod", timeout=30)
print("LOOK", flush=True)
print(h.plain(h.send("look", timeout=20))[-1200:], flush=True)
print("DONE", flush=True)
