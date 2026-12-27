import subprocess
import time
from datetime import datetime, timezone

r = subprocess.run(
    [
        "powershell",
        "-NoProfile",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'grok|disc|agent-host|node' -or ($_.Name -eq 'powershell.exe' -and $_.CommandLine -match 'grok') } | ForEach-Object { '{0}|parent={1}|start={2}|{3}|{4}' -f $_.ProcessId, $_.ParentProcessId, $_.CreationDate, $_.Name, $_.CommandLine }",
    ],
    capture_output=True,
    text=True,
)
print(r.stdout)
if r.stderr.strip():
    print("STDERR", r.stderr)

print("=== memory ===")
m = subprocess.run(
    [
        "powershell",
        "-NoProfile",
        "-Command",
        "Get-CimInstance Win32_OperatingSystem | ForEach-Object { 'freeMB={0} totalMB={1}' -f [int]($_.FreePhysicalMemory/1024), [int]($_.TotalVisibleMemorySize/1024) }; Get-Process grok,disc -ErrorAction SilentlyContinue | ForEach-Object { '{0} pid={1} wsMB={2} pmMB={3} start={4}' -f $_.Name, $_.Id, [int]($_.WorkingSet64/1MB), [int]($_.PrivateMemorySize64/1MB), $_.StartTime }",
    ],
    capture_output=True,
    text=True,
)
print(m.stdout)
print("now", datetime.now(timezone.utc).isoformat())
