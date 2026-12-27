"""Confirm the hunt process is alive. No commands."""
import subprocess
from pathlib import Path

pid = Path(r"C:\mud\mapgo.pid").read_text(encoding="utf-8").strip() if Path(r"C:\mud\mapgo.pid").exists() else ""
print("pidfile", pid or "missing")
if pid.isdigit():
    print(subprocess.check_output(["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"], text=True, errors="replace"))
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace")[-300:])
