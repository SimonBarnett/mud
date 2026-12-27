"""Restart only spectator.py and wait until it serves the page."""
import subprocess
import time
import urllib.request

out = subprocess.check_output(
    [
        "powershell", "-NoProfile", "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'spectator\\.py' } | ForEach-Object { '{0}' -f $_.ProcessId }",
    ],
    text=True, errors="replace",
)
print("found", out)
for line in out.splitlines():
    pid = line.strip()
    if pid.isdigit():
        subprocess.run(["taskkill", "/PID", pid, "/F"], capture_output=True, text=True)
        print("killed", pid)
time.sleep(0.8)
subprocess.Popen(
    [r"C:\Python\Python312\pythonw.exe", "-u", r"C:\mud\spectator.py"],
    cwd=r"C:\mud",
    creationflags=0x08000000,
)
for _ in range(25):
    time.sleep(0.4)
    try:
        with urllib.request.urlopen("http://127.0.0.1:8765/", timeout=3) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            print("http", resp.status, "sync", "syncMapBusy" in body, "running", "/fullmap/running" in body)
            break
    except Exception as exc:
        print("wait", type(exc).__name__)
else:
    raise SystemExit("spectator down")
