import cmd1

def exits():
    chunk = cmd1.one("exits", 30, 1.4)
    line = ""
    for raw in chunk.splitlines():
        if "obvious exit" in raw.lower():
            line = raw.strip().lower()
    parts = []
    if ":" in line:
        body = line.split(":", 1)[1].replace(" and ", ",")
        parts = [p.strip(" .") for p in body.split(",") if p.strip(" .")]
    return parts

for n in range(8):
    parts = exits()
    print(n, parts)
    if "east" in parts or len(parts) == 1 or len(parts) >= 4:
        print("STOP")
        break
    choice = "northwest" if "northwest" in parts else ("north" if "north" in parts else None)
    if not choice:
        print("NO")
        break
    cmd1.one(choice, 30, 1.6)
    print("TOOK", choice)
