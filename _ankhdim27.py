import re
import hunt_loop as h

cmds = []
with open(r"C:\mud\play-console.txt", encoding="utf-8", errors="replace") as handle:
    for number, line in enumerate(handle, start=1):
        if number < 338180:
            continue
        if number > 342000:
            break
        plain = h.plain(line)
        match = re.search(r">> '([^']+)'", plain)
        if not match:
            continue
        cmd = match.group(1).strip().lower()
        if cmd in {
            "north", "south", "east", "west",
            "northeast", "northwest", "southeast", "southwest",
        }:
            cmds.append(cmd)
print("moves", len(cmds))
print(" ".join(cmds[:60]))
