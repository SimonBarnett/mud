import subprocess
from datetime import datetime, timezone

r = subprocess.run(
    [
        "powershell",
        "-NoProfile",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'grok.exe' -or ($_.CommandLine -match 'grok') } | ForEach-Object { '{0}|parent={1}|start={2}|{3}|{4}' -f $_.ProcessId, $_.ParentProcessId, $_.CreationDate, $_.Name, $_.CommandLine }",
    ],
    capture_output=True,
    text=True,
)
print(r.stdout)
print("now", datetime.now(timezone.utc).isoformat())

m = subprocess.run(
    [
        "powershell",
        "-NoProfile",
        "-Command",
        "Get-CimInstance Win32_OperatingSystem | ForEach-Object { 'freeMB={0} totalMB={1}' -f [int]($_.FreePhysicalMemory/1024), [int]($_.TotalVisibleMemorySize/1024) }",
    ],
    capture_output=True,
    text=True,
)
print(m.stdout)
