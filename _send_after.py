"""See whether the newest queued command reached the game. No commands."""
from __future__ import annotations

import re
from pathlib import Path

cmds = Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()
print("CMDS TAIL")
for line in cmds[-6:]:
    print(repr(line))
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-5000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
print("CONSOLE")
print(plain[-1600:])
