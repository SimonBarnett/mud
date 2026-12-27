import subprocess
from datetime import datetime, timezone

r = subprocess.run(
    [
        "powershell",
        "-NoProfile",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'usage --json' -or $_.Name -eq 'bob-ear.exe' } | ForEach-Object { '{0}|parent={1}|start={2}|{3}|{4}' -f $_.ProcessId, $_.ParentProcessId, $_.CreationDate, $_.Name, $_.CommandLine }",
    ],
    capture_output=True,
    text=True,
)
print(r.stdout)
print("now", datetime.now(timezone.utc).isoformat())
