import subprocess
import time
from pathlib import Path

def snap(label):
    r = subprocess.run(
        ["powershell", "-NoProfile", "-Command",
         "Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'grok.exe' -or ($_.Name -eq 'powershell.exe' -and $_.CommandLine -match 'grok.exe') } | ForEach-Object { '{0}|parent={1}|{2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.Name, $_.CommandLine }"],
        capture_output=True, text=True)
    print("===", label, "===")
    print(r.stdout)
    print("settings", Path(r"C:\mud\disc-settings.json").read_text(encoding="utf-8"))

time.sleep(8)
snap("t8")
time.sleep(35)
snap("t43")
