import cmd1

def exits_from(chunk):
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
    chunk = cmd1.one("west", 30, 1.5)
    parts = exits_from(chunk)
    print(n, parts)
    if any(x in chunk.lower() for x in ("shop", "store", "counter")):
        print("SHOP")
        break
    if "west" not in parts and "northwest" not in parts:
        print("STOP")
        break
