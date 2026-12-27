"""Check writers, console tail, and recent alias lines. Sends no MUD command."""
import re
import subprocess
from pathlib import Path

procs = subprocess.check_output(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python|disc' } | Select-Object ProcessId,Name,CommandLine | Format-List",
    ],
    text=True,
    errors="replace",
    creationflags=0x08000000,
)
print(procs)
print("---CMDS---")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-8:]))
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-5000:].decode("utf-8", errors="replace")
print("---TAIL---")
print(re.sub(r"\x1b\[[0-9;]*m", "", raw)[-1800:])
