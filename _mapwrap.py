"""Show recent exit lines and whether they wrap before the period."""
from pathlib import Path

import hunt_loop

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = hunt_loop.plain(text[-12000:])
lines = plain.splitlines()
shown = 0
for i, line in enumerate(lines):
    if "obvious exit" not in line.lower():
        continue
    nxt = lines[i + 1] if i + 1 < len(lines) else ""
    wrap = "." not in line
    print(("WRAP" if wrap else "LINE"), " ".join(line.split())[-90:])
    if wrap:
        print("  NEXT", " ".join(nxt.split())[:90])
    shown += 1
print("COUNT", shown)
print("LOG", Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-3:])
