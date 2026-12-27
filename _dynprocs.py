"""Confirm play session and spectator after the containers restart. Sends no MUD command."""
import subprocess
from pathlib import Path

out = subprocess.check_output(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'spectator\\.py|play_session\\.py' } | Select-Object ProcessId,CreationDate,CommandLine | Format-List",
    ],
    text=True,
    errors="replace",
    creationflags=0x08000000,
)
print(out)
print("CMDS", Path(r"C:\mud\cmds.txt").read_text(encoding="utf-8", errors="replace").splitlines()[-3:])
