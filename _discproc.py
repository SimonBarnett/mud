"""Confirm disc.exe is running. Sends no MUD command."""
import subprocess

out = subprocess.check_output(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Get-Process disc -ErrorAction SilentlyContinue | Select-Object Id,ProcessName | Format-List",
    ],
    text=True,
    errors="replace",
    creationflags=0x08000000,
)
print(out or "disc missing")
