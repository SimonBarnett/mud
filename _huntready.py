"""Check Barleyfold is standing at Five Ways and ready to resume."""
from pathlib import Path

import hunt_loop

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = hunt_loop.plain(text[-3000:])
print("HP", hunt_loop.hp_pair(text[-4000:]))
print("FIGHT", hunt_loop.still_fighting(text[-8000:]))
at = plain.lower().rfind("obvious exit")
print("EXITS", hunt_loop.exits_of(plain[max(0, at - 500) :]))
print("TAIL", " ".join(plain[-240:].split()))
print("PIDFILE", Path(r"C:\mud\morpork.pid").read_text(encoding="utf-8", errors="replace").strip())
