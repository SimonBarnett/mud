"""Show the room and fight state after the stopped hunt. No commands."""
from __future__ import annotations

import re
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_bytes()[-25000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
plain = re.sub(r"39;49m", "", plain)
# Keep from the last consider or the last room look.
marks = [plain.rfind(token) for token in (">> 'consider child'", ">> 'clubiai child'", ">> 'score'", ">> 'south'")]
at = max(marks)
print(plain[at:] if at >= 0 else plain[-4000:])
print("PID10540 check done")
