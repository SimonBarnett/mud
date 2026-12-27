"""Show current room and writers before a sale. No commands."""
import re
import subprocess
from pathlib import Path

out = subprocess.check_output(
    [
        "powershell", "-NoProfile", "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python|disc' } | Select-Object ProcessId,CommandLine | Format-List",
    ],
    text=True, errors="replace",
)
print(out)
raw = Path(r"C:\mud\play-console.txt").read_bytes()[-15000:].decode("utf-8", errors="replace")
plain = re.sub(r"\x1b\[[0-9;]*m", "", raw)
plain = re.sub(r"39;49m", "", plain)
idx = plain.rfind("obvious exit")
print(plain[max(0, idx - 700): idx + 250] if idx >= 0 else plain[-1000:])
print("--- cmds ---")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-6:]))
