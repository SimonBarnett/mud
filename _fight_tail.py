"""Read console after hunt stop. No commands."""
from __future__ import annotations

import re
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_bytes()[-3500:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
print(plain[-1800:])
print("CMDS", Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-8:])
