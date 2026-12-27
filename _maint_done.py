"""Confirm return to Hatchett after maintenance. No commands."""
import re
from pathlib import Path

raw = Path(r"C:\mud\play-console.txt").read_bytes()[-20000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
plain = re.sub(r"39;49m", "", plain)
idx = plain.rfind("obvious exit")
print(plain[max(0, idx - 500): idx + 220])
print("greaves new", "looks as good as new" in plain.lower())
