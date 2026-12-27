import cmd1

FORWARD = ["northwest", "west", "north"]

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
    return parts

def try_shop(parts):
    back = {"east": "west", "west": "east", "north": "south", "south": "north",
            "northeast": "southwest", "northwest": "southeast",
            "southeast": "northwest", "southwest": "northeast"}
    for door in parts:
        if door in FORWARD:
            continue
        if door in ("east", "southeast"):
            continue
        chunk = cmd1.one(door, 30, 1.5)
        low = chunk.lower()
        print("PEEK", door, "shop" in low or "one obvious" in low)
        if "one obvious exit" in low or "shop" in low or "counter" in low:
            sale = cmd1.one("sell mail shirt", 30, 1.5)
            print(sale[-300:])
            if "you sell" in sale.lower():
                print("SOLD")
                return True
            # leave by the only back exit if present
        # step back if we moved
        if "what?" not in low and "doesn't work" not in low:
            ret = back.get(door)
            if ret:
                cmd1.one(ret, 30, 1.4)
    return False

for n in range(10):
    parts = exits()
    print(n, parts)
    if try_shop(parts):
        break
    choice = next((d for d in FORWARD if d in parts), None)
    if not choice:
        print("NOFORWARD")
        break
    cmd1.one(choice, 30, 1.5)
    print("TOOK", choice)
