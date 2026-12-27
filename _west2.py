import cmd1

def exits():
    chunk = cmd1.one("exits", 30, 1.6)
    line = ""
    for raw in chunk.splitlines():
        if "obvious exit" in raw.lower():
            line = raw.strip().lower()
    parts = []
    if ":" in line:
        body = line.split(":", 1)[1]
        body = body.replace(" and ", ",")
        parts = [p.strip(" .") for p in body.split(",") if p.strip(" .")]
    return line, parts

for n in range(14):
    line, parts = exits()
    print(n, line)
    if "northeast" in parts or len(parts) >= 5:
        print("STOP")
        break
    if "west" not in parts:
        print("NOWEST")
        break
    cmd1.one("west", 30, 1.8)
