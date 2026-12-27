import subprocess
import time

cmd = (
    "$ids = @(Get-Process grok -ErrorAction SilentlyContinue | ForEach-Object { $_.Id }); "
    "foreach ($id in $ids) { "
    "$sw = [Diagnostics.Stopwatch]::StartNew(); "
    "try { $p = Get-CimInstance Win32_Process -Filter \"ProcessId=$id\"; "
    "'{0}|parent={1}|ms={2}' -f $id, $p.ParentProcessId, $sw.ElapsedMilliseconds } "
    "catch { '{0}|ERR|{1}|ms={2}' -f $id, $_, $sw.ElapsedMilliseconds } }"
)
for i in range(5):
    t0 = time.time()
    r = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True)
    print("pass", i, "wall_ms", int((time.time() - t0) * 1000))
    print(r.stdout.strip())
    if r.stderr.strip():
        print("STDERR", r.stderr.strip()[:300])
