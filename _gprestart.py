"""Show the hunt step and whether a fight is open before the GP restart."""
from pathlib import Path

import hunt_loop

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
print("FIGHT", hunt_loop.still_fighting(text[-12000:]))
print("HP", hunt_loop.hp_pair(text[-20000:]))
print("LOG", Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-3:])
plain = hunt_loop.plain(text[-1500:])
print("TAIL", " ".join(plain[-220:].split()))
