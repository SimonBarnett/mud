"""Confirm the west exit and horse follow. Sends no commands."""
from pathlib import Path
import re
import exit_stall

text = re.sub(
    r"\x1b\[[0-9;]*m",
    "",
    Path(r"C:\mud\play-console.txt").read_bytes()[-8000:].decode("utf-8", "replace"),
)
at = text.rfind(">> 'west'")
print(text[at:at + 700] if at >= 0 else "no west")
print("COMPARE", exit_stall.compare())
