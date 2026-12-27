"""Show the latest alias and nickname listings. No commands."""
from __future__ import annotations

import re
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
for cmd, header in (("alias", "You currently have the following aliases:"), ("nickname", "You have the following nicknames:")):
    at = plain.rfind(">> '" + cmd + "'")
    print("CMD", cmd, "AT", at)
    if at < 0:
        continue
    chunk = plain[at : at + 1800]
    print(chunk[:1800])
    print("---END", cmd, "---")
