"""Confirm the hunt process is alive. No commands."""
import subprocess
from pathlib import Path

pid = Path(r"C:\mud\mapgo.pid").read_text(encoding="utf-8").strip()
out = subprocess.check_output(
    ["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"],
    text=True, errors="replace",
)
print("pid", pid)
print(out)
