"""Wait until queued hunt commands finish, then print the resume step."""
import time
from pathlib import Path

import hunt_loop

console = Path(r"C:\mud\play-console.txt")
last = console.stat().st_size
stable = 0
deadline = time.time() + 20
while time.time() < deadline:
    time.sleep(1)
    size = console.stat().st_size
    if size == last:
        stable += 1
        if stable >= 3:
            break
    else:
        stable = 0
        last = size

text = console.read_text(encoding="utf-8", errors="replace")
print("FIGHT", hunt_loop.still_fighting(text[-12000:]))
print("LOG", Path(r"C:\mud\morpork.log").read_text(encoding="utf-8", errors="replace").splitlines()[-4:])
plain = hunt_loop.plain(text[-1800:])
at = plain.lower().rfind("obvious exit")
print("ROOM", " ".join(plain[max(0, at - 160) : at + 80].split()) if at >= 0 else "no-exit")
print("TAIL", " ".join(plain[-180:].split()))
print("CMDS", Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-4:])
