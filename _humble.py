import cmd1

def exits_of(chunk):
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
    chunk = cmd1.one("east", 25, 1.4)
    parts = exits_of(chunk)
    print(n, parts)
    low = chunk.lower()
    if "what?" in low or "doesn't work" in low:
        print("STOP")
        break
    if len(parts) >= 5:
        print("JUNCTION")
        break
