import subprocess
import time
r = subprocess.run(
    ["powershell", "-NoProfile", "-Command",
     "Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -eq 12976 -or $_.ParentProcessId -eq 12976 -or $_.ParentProcessId -eq 15008 -or $_.Name -eq 'grok.exe' } | ForEach-Object { '{0}|parent={1}|start={2}|{3}|[{4}]' -f $_.ProcessId, $_.ParentProcessId, $_.CreationDate, $_.Name, $_.CommandLine }"],
    capture_output=True, text=True)
print(r.stdout)
print("settings check")
print(open(r"C:\mud\disc-settings.json", encoding="utf-8").read())
