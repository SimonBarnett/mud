import subprocess
import time
from pathlib import Path

def snapshot():
    r = subprocess.run(
        ["powershell", "-NoProfile", "-Command",
         "Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'grok.exe' -or $_.Name -eq 'disc.exe' -or ($_.Name -eq 'powershell.exe' -and $_.CommandLine -match 'grok.exe') } | ForEach-Object { '{0}|parent={1}|{2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.Name, $_.CommandLine }"],
        capture_output=True, text=True)
    print(r.stdout)
    print("settings", Path(r"C:\mud\disc-settings.json").read_text(encoding="utf-8"))

print("=== t0 ===")
snapshot()
time.sleep(35)
print("=== t35 ===")
snapshot()
