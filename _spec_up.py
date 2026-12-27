"""Check spectator and hunt processes, and start spectator if it is down."""
import subprocess
import time
import urllib.request

out = subprocess.check_output(
    [
        "powershell", "-NoProfile", "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'spectator|play_session|_mapgo' } | Select-Object ProcessId,CommandLine | Format-List",
    ],
    text=True, errors="replace",
)
print(out)
try:
    with urllib.request.urlopen("http://127.0.0.1:8765/", timeout=3) as resp:
        print("http", resp.status)
except Exception as exc:
    print("http fail", type(exc).__name__, exc)
