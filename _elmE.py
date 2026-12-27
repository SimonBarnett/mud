import cmd1

def parts_of(chunk):
    line = ""
    for raw in chunk.splitlines():
        if "obvious exit" in raw.lower():
            line = raw.strip().lower()
    if ":" not in line:
        return []
    body = line.split(":", 1)[1].replace(" and ", ",")
    return [p.strip(" .") for p in body.split(",") if p.strip(" .")]

for n in range(14):
    chunk = cmd1.one("east", 25, 1.3)
    parts = parts_of(chunk)
    low = " ".join(chunk.split()).lower()
    print(n, parts)
    if "pitts" in low or "shop" in low and "one obvious" in low:
        print("MARK")
        print(low[-200:])
        break
    if "what?" in low or "doesn't work" in low or "east" not in parts:
        print("STOP")
        break
