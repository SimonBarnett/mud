"""Confirm the resumed hunt process and recent console. No commands."""
import subprocess
from pathlib import Path
import re

pid = Path(r"C:\mud\mapgo.pid").read_text(encoding="utf-8").strip()
print("mapgo.pid", pid)
ps = subprocess.check_output(
    [
        "powershell",
        "-NoProfile",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python|disc' } | Select-Object ProcessId,Name,CommandLine | Format-List",
    ],
    text=True,
    errors="replace",
)
print(ps)
print("=== mapgo.log ===")
print(Path(r"C:\mud\mapgo.log").read_text(encoding="utf-8", errors="replace"))
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-80000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
plain = re.sub(r"39;49m", "", plain)
idx = plain.rfind("obvious exit")
print("=== room ===")
print(plain[max(0, idx - 500): idx + 180])
print("=== recent cmds ===")
cmds = Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()
print("\n".join(cmds[-12:]))
low = plain.lower()
for needle in ("clubiai horse", "clubiai dobin", "kill the blood bay", "you die", "idled out"):
    print(needle, needle in low)
