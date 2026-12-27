import cmd1

def exits():
    chunk = cmd1.one("exits", 25, 1.2)
    line = ""
    for raw in chunk.splitlines():
        if "obvious exit" in raw.lower():
            line = raw.strip().lower()
    if ":" not in line:
        return []
    body = line.split(":", 1)[1].replace(" and ", ",")
    return [p.strip(" .") for p in body.split(",") if p.strip(" .")]

for n in range(12):
    parts = exits()
    print(n, parts)
    if "east" not in parts:
        print("STOP")
        break
    if "southeast" in parts and "west" in parts and len(parts) <= 4:
        print("MAYBE_PITTS")
        break
    cmd1.one("east", 25, 1.3)
