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

route = ["west", "southeast", "south", "southeast", "south", "southeast", "south"]
for step in route:
    parts = exits()
    print("AT", parts, "GO", step)
    if step not in parts:
        print("MISSING")
        break
    cmd1.one(step, 30, 1.6)
else:
    parts = exits()
    print("DONE", parts)
