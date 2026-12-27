import hunt_loop as h

text = h.plain(h.console()[-120000:])
parts = text.split(">> '")
for part in parts:
    if not part.startswith(("east'", "northeast'", "southeast'", "west'")):
        continue
    low = part.lower()
    if "obvious exit" not in low:
        continue
    if "seven sleepers" not in low and "chronon" not in low and "salis" not in low and "prouts" not in low:
        continue
    cmd = part.split("'", 1)[0]
    flat = " ".join(part.split())
    at = flat.lower().find("there are")
    if at < 0:
        at = flat.lower().find("there is")
    print(cmd, "|", flat[flat.find("'")+1:at][:140], "|", flat[at:at+70])
