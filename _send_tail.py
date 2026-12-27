"""Show the console after the latest login. No commands."""
from __future__ import annotations

import re
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_bytes()[-120000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
plain = re.sub(r"39;49m", "", plain)
at = plain.rfind(">> 'Barleyfold'")
print(plain[at:] if at >= 0 else plain[-2500:])
print("---CMDS---")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-8:]))
