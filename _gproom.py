"""Show the room after the stopped hunt's last completed step."""
from pathlib import Path

import hunt_loop

text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = hunt_loop.plain(text[-8000:])
at = plain.lower().rfind("obvious exit")
print("ROOM", " ".join(plain[max(0, at - 220) : at + 90].split()) if at >= 0 else "no-exit")
print("LOG", Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-2:])
