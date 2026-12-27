import cmd1

def exits():
    chunk = cmd1.one("exits", 30, 1.3)
    line = ""
    for raw in chunk.splitlines():
        if "obvious exit" in raw.lower():
            line = raw.strip().lower()
    parts = []
    if ":" in line:
        body = line.split(":", 1)[1].replace(" and ", ",")
        parts = [p.strip(" .") for p in body.split(",") if p.strip(" .")]
    lit = "it's dark" not in chunk.lower()
    return parts, lit, chunk

for n in range(12):
    parts, lit, chunk = exits()
    print(n, parts, "LIT" if lit else "DARK")
    if lit and "shop" in chunk.lower():
        print("SHOPTEXT")
        break
    if set(parts) != {"west", "east"} and n > 0:
        print("CHANGED")
        break
    if "west" not in parts:
        print("NOWEST")
        break
    cmd1.one("west", 30, 1.5)
