import subprocess
import time
from datetime import datetime, timezone

def ps(cmd):
    r = subprocess.run(
        ["powershell", "-NoProfile", "-Command", cmd],
        capture_output=True,
        text=True,
    )
    print(r.stdout)
    if r.stderr.strip():
        print("STDERR", r.stderr)
    return r.returncode

print("set machine env", datetime.now(timezone.utc).isoformat())
code = ps(
    "[Environment]::SetEnvironmentVariable('BOB_EAR_SKIP_GROK_USAGE','1','Machine'); "
    "$v = [Environment]::GetEnvironmentVariable('BOB_EAR_SKIP_GROK_USAGE','Machine'); "
    "Write-Output ('machine-skip=' + $v)"
)
if code != 0:
    raise SystemExit(code)

print("restart ircBob")
code = ps("Restart-Service ircBob; Start-Sleep -Seconds 4; (Get-Service ircBob).Status")
if code != 0:
    raise SystemExit(code)

print("ear after restart")
ps(
    "Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'bob-ear.exe' } | ForEach-Object { '{0}|parent={1}|start={2}|{3}' -f $_.ProcessId, $_.ParentProcessId, $_.CreationDate, $_.CommandLine }"
)
