"""Show the score and guild points just before the latest clubiai."""
from pathlib import Path

import hunt_loop

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = hunt_loop.plain(text[-20000:])
at = plain.rfind(">> 'clubiai ")
print("CLUBIAI", at)
if at >= 0:
    window = plain[max(0, at - 500) : at + 80]
    print("BEFORE", " ".join(window.split()))
scores = [line.strip() for line in plain.splitlines() if "guild points" in line.lower()]
print("SCORE", scores[-1] if scores else "none")
print("LOG", Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-3:])
