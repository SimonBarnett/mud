"""Confirm arrival after the stable hunt. No commands."""
from __future__ import annotations

import re
from pathlib import Path

import daftjunk_minimap
import hunt_loop as h

raw = Path(r"C:\mud\play-console.txt").read_bytes()[-6000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
plain = re.sub(r"39;49m", "", plain)
print(plain[-1800:])
text = Path(r"C:\mud\play-console.txt").read_text(encoding="utf-8", errors="replace")
fix = daftjunk_minimap.locate(text)
print("FIX", fix.get("room_id"), fix.get("name"), fix.get("x"), fix.get("y"))
print("PID", Path(r"C:\mud\mapgo.pid").exists())
print("LOGEND", Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace").splitlines()[-1])
