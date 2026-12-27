"""Restart spectator.py only. Leave the play session running. Sends no MUD command."""
import subprocess
import time
import urllib.request

out = subprocess.check_output(
    [
        "powershell",
        "-NoProfile",
        "-WindowStyle",
        "Hidden",
        "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'spectator\\.py' } | ForEach-Object { $_.ProcessId }",
    ],
    text=True,
    errors="replace",
    creationflags=0x08000000,
)
pids = [line.strip() for line in out.splitlines() if line.strip().isdigit()]
print("old", pids)
for pid in pids:
    subprocess.run(["taskkill", "/PID", pid, "/F"], capture_output=True, text=True)
time.sleep(0.8)
proc = subprocess.Popen(
    [r"C:\Python\Python312\pythonw.exe", "-u", r"C:\mud\spectator.py"],
    cwd=r"C:\mud",
    creationflags=0x08000000,
)
print("started", proc.pid)
ok = False
for _ in range(40):
    time.sleep(0.5)
    try:
        with urllib.request.urlopen("http://127.0.0.1:8765/", timeout=3) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            print(
                "http",
                resp.status,
                "sync",
                "syncPackContainers" in body,
                "saddle",
                'data-container="saddlebags"' in body,
            )
            ok = resp.status == 200 and "syncPackContainers" in body
            break
    except Exception as exc:
        print("wait", type(exc).__name__)
if not ok:
    raise SystemExit("spectator did not serve the dynamic containers page")
