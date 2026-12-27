import re
import hunt_loop as h

cmds = []
with open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace") as handle:
    for number, line in enumerate(handle, start=1):
        if number < 335805:
            continue
        if number > 338500:
            break
        plain = h.plain(line)
        match = re.search(r">> '([^']+)'", plain)
        if match:
            cmd = match.group(1).strip().lower()
            if cmd in {
                "north", "south", "east", "west",
                "northeast", "northwest", "southeast", "southwest",
                "up", "down", "out",
            }:
                cmds.append((number, cmd))
print("moves", len(cmds))
for number, cmd in cmds[:80]:
    print(number, cmd)
