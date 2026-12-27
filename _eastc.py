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

for n in range(6):
    chunk = cmd1.one("east", 25, 1.4)
    parts = parts_of(chunk)
    print(n, parts)
    if len(parts) >= 6:
        print("CATTLE")
        break
    if "east" not in parts:
        print("STOP")
        break
