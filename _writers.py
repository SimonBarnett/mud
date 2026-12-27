"""List live command writers. No commands."""
import subprocess
from pathlib import Path

out = subprocess.check_output(
    [
        "powershell", "-NoProfile", "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'python' } | Select-Object ProcessId,CommandLine | Format-List",
    ],
    text=True, errors="replace",
)
print(out)
print("cmds tail:")
print("\n".join(Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-6:]))
print("mapgo.pid", Path(r"C:\mud\mapgo.pid").exists())
