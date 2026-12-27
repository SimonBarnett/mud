import cmd1

PREFER = ["northwest", "north", "west", "northeast"]

def exits():
    chunk = cmd1.one("exits", 30, 1.5)
    line = ""
    for raw in chunk.splitlines():
        if "obvious exit" in raw.lower():
            line = raw.strip().lower()
    parts = []
    if ":" in line:
        body = line.split(":", 1)[1].replace(" and ", ",")
        parts = [p.strip(" .") for p in body.split(",") if p.strip(" .")]
    return parts

for n in range(10):
    parts = exits()
    print(n, parts)
    if len(parts) == 1:
        print("INTERIOR")
        break
    choice = next((d for d in PREFER if d in parts), None)
    if not choice:
        print("NOFORWARD")
        break
    cmd1.one(choice, 30, 1.8)
    print("TOOK", choice)
