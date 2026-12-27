import subprocess
from pathlib import Path

r = subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "Get-CimInstance Win32_Process -Filter \"ProcessId=10872 OR ProcessId=15436 OR ProcessId=14680 OR ProcessId=924 OR ProcessId=12424\" | ForEach-Object { '{0}|parent={1}|{2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.Name, $_.CommandLine }"],
    capture_output=True, text=True)
print(r.stdout)
print("settings", Path(r"C:\mud\disc-settings.json").read_text(encoding="utf-8"))

# WMI command line of current disc grok
r2 = subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "Get-CimInstance Win32_Process -Filter \"Name='grok.exe'\" | ForEach-Object { '{0}|{1}' -f $_.ProcessId, $_.CommandLine }"],
    capture_output=True, text=True)
print("grok lines")
print(r2.stdout)
print(r2.stderr)
