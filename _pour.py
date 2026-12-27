import hunt_loop as h

def show(cmd: str) -> str:
    text = h.plain(h.send(cmd, timeout=20))
    print(text, flush=True)
    return text.lower()

low = show("pour tea into waterskin")
if "what?" in low or "cannot find" in low or "no match" in low or "don't have" in low or "do not have" in low:
    got = show("get large light lilac bottle from backpack")
    if "you get" in got:
        show("pour tea from lilac bottle into waterskin")
print("DONE", flush=True)
