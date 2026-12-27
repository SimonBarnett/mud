import hunt_loop as h

plain = h.plain(open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace").read())
idx = plain.rfind(">> 'southeast'\n")
# print last several movement arrivals
cmds = []
start = 0
while True:
    at = plain.find(">> '", start)
    if at < 0:
        break
    end = plain.find("'", at + 4)
    cmd = plain[at+4:end]
    if cmd in ("southeast", "east", "northwest", "southwest", "west"):
        chunk = plain[at:at+700]
        exits = ""
        for line in chunk.splitlines():
            if "obvious exit" in line.lower():
                exits = " ".join(line.split())
                break
        brief = ""
        for line in chunk.splitlines():
            if "Dimwell" in line or "Endless" in line or "well-to-do" in line or "downmarket" in line or "high society" in line:
                brief = " ".join(line.split())[:90]
                break
        cmds.append((cmd, exits, brief))
    start = at + 4
for item in cmds[-12:]:
    print(item)
