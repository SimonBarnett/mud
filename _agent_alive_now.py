import subprocess
from datetime import datetime, timezone

r = subprocess.run(
    [
        "powershell",
        "-NoProfile",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'grok.exe' -or ($_.Name -eq 'powershell.exe' -and $_.CommandLine -match 'grok.exe') } | ForEach-Object { '{0}|parent={1}|start={2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.CreationDate, $_.CommandLine }",
    ],
    capture_output=True,
    text=True,
)
print(r.stdout)
print("now", datetime.now(timezone.utc).isoformat())
