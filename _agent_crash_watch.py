import subprocess
import time
from datetime import datetime, timezone

seen = set()
deadline = time.time() + 75
print("watch start", datetime.now(timezone.utc).isoformat(), flush=True)
while time.time() < deadline:
    r = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            "Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'grok.exe' -or ($_.Name -eq 'powershell.exe' -and $_.CommandLine -match 'grok') } | ForEach-Object { '{0}|parent={1}|{2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.Name, $_.CommandLine }",
        ],
        capture_output=True,
        text=True,
    )
    lines = [ln.strip() for ln in r.stdout.splitlines() if ln.strip()]
    now = set(lines)
    for ln in sorted(now - seen):
        print(datetime.now(timezone.utc).strftime("%H:%M:%S"), "START", ln, flush=True)
    for ln in sorted(seen - now):
        print(datetime.now(timezone.utc).strftime("%H:%M:%S"), "STOP", ln, flush=True)
    seen = now
    time.sleep(1)
print("watch end", datetime.now(timezone.utc).isoformat(), flush=True)
