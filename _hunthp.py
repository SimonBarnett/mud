"""Print the latest hit-point line from the console tail."""
from pathlib import Path

import hunt_loop

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = hunt_loop.plain(text[-20000:])
hits = [line.strip() for line in plain.splitlines() if "hp:" in line.lower()]
print("HP", hits[-1] if hits else "none")
print("PAIR", hunt_loop.hp_pair(text[-20000:]))
